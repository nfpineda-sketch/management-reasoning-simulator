"""El mapa MEDIDO de la integración progresiva del núcleo común en el simulador, y lo que falta para cada paso.

QUÉ ES. Una lectura, no una palanca. Clasifica cada capacidad del núcleo común según cómo está (o no está) cableada
en el tiempo de ejecución, y para cada paso siguiente nombra la **condición exacta** que falta y de qué tipo es:
trabajo de ingeniería, una certificación de linaje, el procedimiento de enmienda del congelamiento de la Fase 2, o
una **decisión docente**. Es el inventario del encargo convertido en código determinista, para que deje de
reconstruirse a mano cada ciclo y para que la frase «falta X» se pueda comprobar.

POR QUÉ ES UN MÓDULO PURO. No importa **nada** del repositorio: ni `clinical_core`, ni la capa de la Fase 3, ni la
aplicación. Todas las declaraciones le llegan como argumentos. Tres consecuencias, y son el punto:

  * no es un cruce nuevo hacia el núcleo (el invariante de `test_shadow_core_isolation.py` sigue valiendo igual:
    los únicos cruces siguen siendo el puente declarado de la sombra y `runtime_authority`, y sus únicos
    lectores `app.py` y
    `pilot_acceptance.py`);
  * no está en la declaración única de la capa (`LAYER_SOURCES`), así que **no mueve el digesto de la capa**
    que llevan los artefactos
    ya publicados;
  * no puede leer una bandera, un Secret, un archivo ni una variable de entorno, porque no importa `os`. Lo que
    diga depende sólo de lo que el llamador le pase, y el llamador de hoy es código de pruebas.

LO QUE NO HACE, Y NO PUEDE HACER. No concede autoridad, no amplía el dominio, no abre la compuerta, no registra ni
promueve una concesión, no escribe nada y no toca lo que ve el residente. Dos reglas lo hacen estructural en vez de
prometido, y `test_phase3_integration_map.py` las ataca con controles negativos:

  1. una condición de tipo ``FACULTY_DECISION_REQUIRED`` **nunca** se reporta satisfecha, cualquiera que sea la
     evidencia que se le inyecte: el constructor de ``Condition`` la fuerza a ``False``. Ninguna combinación de
     entradas la vuelve verdadera, así que este módulo no puede «promover por declaración»;
  2. una variable se reporta con autoridad **sólo** si la concesión viva la nombra **y** la propiedad declarada del
     tiempo de ejecución dice que es del núcleo común. Si una de las dos falta, degrada a sombra o a no cableada: el
     caso por omisión es siempre el más restrictivo.

CÓMO SE LEE. `capabilities()` da el mapa por capacidad (módulo o mecanismo) y `variables()` el mapa por variable
observable. `blockers_for()` da, para un paso concreto, la lista ordenada de condiciones con su tipo. `summary()`
cuenta. Nada de eso es una aprobación: una condición satisfecha es una condición satisfecha, no un permiso.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Iterable, Mapping, Sequence

MODULE_VERSION = "P3-INTEGRATION-MAP-1"
DECISION_REFERENCE = "docs/PHASE3_PROGRESSIVE_INTEGRATION_MAP.md"

# -- los cinco estados de cableado -------------------------------------------------------------------------------

#: La autoridad viva de desarrollo la escribe, dentro del alcance que la concesión nombra.
WIRED_WITH_DEVELOPMENT_AUTHORITY = "WIRED_WITH_DEVELOPMENT_AUTHORITY"
#: El núcleo la calcula en vivo junto al motor, sin autoridad y sin visibilidad.
WIRED_SHADOW_ONLY = "WIRED_SHADOW_ONLY"
#: La plomería existe y una constante de código se niega a armarla. Ninguna bandera la abre.
DORMANT_NOT_ACTIVABLE = "DORMANT_NOT_ACTIVABLE"
#: El código existe y ningún ejecutable registrado lo lee.
BUILT_BUT_UNREAD = "BUILT_BUT_UNREAD"
#: No hay camino: el motor heredado es la única autoridad y nada del núcleo llega a esta variable.
NOT_WIRED = "NOT_WIRED"
STATES = (WIRED_WITH_DEVELOPMENT_AUTHORITY, WIRED_SHADOW_ONLY, DORMANT_NOT_ACTIVABLE,
          BUILT_BUT_UNREAD, NOT_WIRED)

# -- los cuatro tipos de condición que falta ---------------------------------------------------------------------

#: Lo decide una persona docente. Este módulo NUNCA la reporta satisfecha.
FACULTY_DECISION_REQUIRED = "FACULTY_DECISION_REQUIRED"
#: Exige que el linaje certifique el núcleo activo (una corrida de certificación, no una decisión clínica).
CERTIFICATION_REQUIRED = "CERTIFICATION_REQUIRED"
#: Exige el procedimiento de enmienda del congelamiento de la Fase 2 (editar una fuente congelada mueve un digesto).
PHASE2_AMENDMENT_REQUIRED = "PHASE2_AMENDMENT_REQUIRED"
#: Trabajo de código, sin decisión: construir, enrutar, mapear o probar.
ENGINEERING_REQUIRED = "ENGINEERING_REQUIRED"
CONDITION_KINDS = (FACULTY_DECISION_REQUIRED, CERTIFICATION_REQUIRED, PHASE2_AMENDMENT_REQUIRED,
                   ENGINEERING_REQUIRED)
#: Los tipos que ningún trabajo de esta línea puede cerrar por sí solo.
NOT_OURS_TO_CLOSE = (FACULTY_DECISION_REQUIRED, PHASE2_AMENDMENT_REQUIRED)

#: Las etiquetas de propiedad que el tiempo de ejecución declara (`runtime_authority.ownership`). Se nombran aquí
#: como literales para que un cambio de una de ellas rompa una prueba en vez de pasar inadvertido.
OWNER_COMMON = "common_authority"
OWNER_LEGACY = "legacy_authority"
OWNER_DERIVED = "derived_in_display_from_common"
OWNER_COMPARISON = "comparison_only"
OWNERS = (OWNER_COMMON, OWNER_LEGACY, OWNER_DERIVED, OWNER_COMPARISON)


@dataclasses.dataclass(frozen=True)
class Condition:
    """Una condición que falta (o que ya se cumple) para un paso de integración.

    ``satisfied`` se **fuerza a False** cuando el tipo es ``FACULTY_DECISION_REQUIRED``: una decisión docente no se
    deduce de la evidencia, y un llamador que pase ``satisfied=True`` no consigue nada. Es la garantía estructural
    de que este mapa no puede declarar concedido lo que nadie concedió.
    """

    name: str
    kind: str
    satisfied: bool
    detail: str = ""

    def __post_init__(self) -> None:
        if self.kind not in CONDITION_KINDS:
            raise ValueError(f"tipo de condición desconocido: {self.kind!r}")
        if self.kind == FACULTY_DECISION_REQUIRED and self.satisfied:
            object.__setattr__(self, "satisfied", False)

    def to_dict(self) -> dict:
        return {"name": self.name, "kind": self.kind, "satisfied": self.satisfied, "detail": self.detail}


@dataclasses.dataclass(frozen=True)
class Capability:
    """Una capacidad del núcleo común: cómo está cableada, y qué falta para el paso siguiente."""

    capability_id: str
    what_it_is: str
    state: str
    module: str
    in_the_layer_digest: bool
    next_step: str
    conditions: tuple = ()

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"estado de cableado desconocido: {self.state!r}")

    @property
    def missing(self) -> tuple:
        return tuple(condition for condition in self.conditions if not condition.satisfied)

    @property
    def blocked_by_a_decision(self) -> bool:
        return any(condition.kind in NOT_OURS_TO_CLOSE for condition in self.missing)

    def to_dict(self) -> dict:
        return {"capability_id": self.capability_id, "what_it_is": self.what_it_is, "state": self.state,
                "module": self.module, "in_the_layer_digest": self.in_the_layer_digest,
                "next_step": self.next_step, "blocked_by_a_decision": self.blocked_by_a_decision,
                "conditions": [condition.to_dict() for condition in self.conditions],
                "missing": [condition.name for condition in self.missing]}


def _names(value: Any) -> frozenset:
    """Los nombres de una secuencia o de un mapeo, sin creerle el tipo a nadie."""
    if isinstance(value, Mapping):
        return frozenset(str(key) for key in value)
    if isinstance(value, (str, bytes)) or not isinstance(value, Iterable):
        return frozenset()
    return frozenset(str(item) for item in value)


# -- el mapa por variable ----------------------------------------------------------------------------------------

def variable_state(name: str, *, ownership: Mapping[str, str], granted_domain: Sequence[str],
                   compared_live: Sequence[str] = ()) -> str:
    """Cómo está cableada UNA variable observable, por el camino más restrictivo que la evidencia permite.

    La regla de la autoridad es conjuntiva a propósito: hace falta que la concesión viva nombre la variable **y**
    que la propiedad declarada diga que es del núcleo común. Una concesión que nombra una variable que el tiempo de
    ejecución sigue dando por heredada no es autoridad: es una incoherencia, y aquí se lee como sombra.
    """
    owner = str(dict(ownership).get(str(name), "")) or OWNER_LEGACY
    granted = str(name) in _names(granted_domain)
    if owner == OWNER_COMMON:
        return WIRED_WITH_DEVELOPMENT_AUTHORITY if granted else WIRED_SHADOW_ONLY
    if owner == OWNER_DERIVED:
        # Derivada en pantalla de la que sí tiene autoridad: está dentro del paso sólo si su fuente lo está.
        return WIRED_WITH_DEVELOPMENT_AUTHORITY if granted else WIRED_SHADOW_ONLY
    if owner == OWNER_COMPARISON:
        return WIRED_SHADOW_ONLY
    return WIRED_SHADOW_ONLY if str(name) in _names(compared_live) else NOT_WIRED


def variables(*, ownership: Mapping[str, str], granted_domain: Sequence[str],
              comparison_domains: Mapping[str, str], compared_live: Sequence[str] | None = None) -> dict:
    """El mapa completo por variable: estado, dominio de comparación y propiedad declarada.

    `compared_live` son las variables que la sombra en vivo compara de verdad. Por omisión son las del mapa de
    dominios de comparación, que es lo que la capa declara comparable: una variable que no está ahí la sombra la
    informa `NOT_COMPARABLE`, y aquí se lee como no cableada.
    """
    live = tuple(comparison_domains) if compared_live is None else compared_live
    result = {}
    for name in sorted(set(dict(ownership)) | set(dict(comparison_domains))):
        result[name] = {
            "state": variable_state(name, ownership=ownership, granted_domain=granted_domain,
                                    compared_live=live),
            "owner": str(dict(ownership).get(name, "")) or None,
            "domain": str(dict(comparison_domains).get(name, "")) or None,
            "granted": name in _names(granted_domain)}
    return result


def promotion_conditions(name: str, *, ownership: Mapping[str, str], granted_domain: Sequence[str],
                         lineage_certified: bool, gate_conditions: Mapping[str, bool] | None = None,
                         consequential_readers: Sequence[str] = (),
                         frozen_readers: Sequence[str] = ()) -> tuple:
    """Las condiciones que una promoción de ESTA variable a autoridad de desarrollo tendría que satisfacer.

    El orden es el del costo creciente, no el de la importancia: primero lo que ya se puede comprobar con el código
    en la mano, al final lo que sólo una persona docente puede resolver. Una variable ya concedida devuelve las
    mismas condiciones; lo que cambia es cuáles están satisfechas.
    """
    gate = {str(key): bool(value) for key, value in dict(gate_conditions or {}).items()}
    granted = str(name) in _names(granted_domain)
    unrouted = tuple(str(reader) for reader in consequential_readers)
    frozen = _names(frozen_readers)
    conditions = [
        Condition("lineage_certified", CERTIFICATION_REQUIRED, bool(lineage_certified),
                  "el núcleo activo tiene que ser un miembro CERTIFIED del linaje; mientras sea CANDIDATE la "
                  "condición `phase2_digest` de la compuerta falla y ninguna corrida ordinaria abre autoridad"),
        Condition("declared_ownership", ENGINEERING_REQUIRED,
                  str(dict(ownership).get(str(name), "")) in (OWNER_COMMON, OWNER_DERIVED),
                  "`runtime_authority.ownership` tiene que declarar la variable del núcleo común (o derivada de "
                  "una que lo sea); hoy toda variable fuera de sbp/dbp/map es `legacy_authority` o "
                  "`comparison_only`"),
        Condition("consequential_readers_routed", ENGINEERING_REQUIRED, not unrouted,
                  "cada lector ejecutable que cambie algo más que una frase tiene que estar enrutado por una vista "
                  f"explícita antes de que el valor común lo alcance; sin enrutar: {len(unrouted)}"),
        Condition("frozen_readers_amended", PHASE2_AMENDMENT_REQUIRED, not frozen,
                  "los lectores que viven en una fuente del congelamiento de calibración de la Fase 2 no se pueden "
                  f"enrutar sin el procedimiento de enmienda; hoy son {sorted(frozen)}"),
        Condition("gate_holds_but_for_the_lineage", ENGINEERING_REQUIRED,
                  all(value for key, value in gate.items() if key != "phase2_digest") if gate else False,
                  "las demás condiciones de la compuerta tienen que seguir cumpliéndose con el dominio ampliado "
                  "(el dominio es parte de la compuerta: `authority_domain` exige la tupla exacta)"),
        Condition("new_versioned_grant", FACULTY_DECISION_REQUIRED, granted,
                  "una concesión publicada nunca se edita: ampliar el dominio exige una VERSIÓN nueva, con su "
                  "huella, que nombre la variable; emitirla es un acto docente"),
        Condition("approved_snapshot_for_the_variable", FACULTY_DECISION_REQUIRED, False,
                  "el registro de instantáneas aprobadas para autoridad tiene que contener un punto que fije el "
                  "valor de esta variable; hoy sólo hay puntos de presión"),
        Condition("faculty_review_of_the_trajectories", FACULTY_DECISION_REQUIRED, False,
                  "la revisión docente humana de las trayectorias en que esta variable se mueve; sin ella la "
                  "promoción se apoyaría en una lectura de IA, que no es una revisión docente"),
    ]
    return tuple(conditions)


# -- la elegibilidad de la sombra en vivo, por familia -----------------------------------------------------------

#: Las dos maneras, y las únicas dos, en que la llegada de una familia puede ser honesta en un encuentro vivo.
#: La primera es la de la hemorragia digestiva: el mapeo deriva las anclas DEL estado vivo. La segunda es la del
#: opioide: el mapeo usa la llegada redactada y `arrival_identity` **rechaza visiblemente** una corrida cuya llegada
#: viva no sea esa. Una familia que no tiene ninguna de las dos correría la trayectoria de un paciente de
#: referencia y la rotularía como la de este paciente.
ARRIVAL_DERIVED_FROM_THE_LIVE_STATE = "ARRIVAL_DERIVED_FROM_THE_LIVE_STATE"
ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT = "ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT"
NO_HONEST_ARRIVAL_MECHANISM = "NO_HONEST_ARRIVAL_MECHANISM"
ARRIVAL_MECHANISMS = (ARRIVAL_DERIVED_FROM_THE_LIVE_STATE, ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT,
                      NO_HONEST_ARRIVAL_MECHANISM)

#: La acción que todas las familias mapean. Mapear sólo ésta es la señal medible de que el tratamiento que define
#: el manejo correcto de la familia no tiene escritor común. Es un INDICADOR, no un juicio clínico.
UNIVERSAL_TREATMENT = "oxygen"


def arrival_mechanism(*, anchors_reads_the_live_state: bool, declares_arrival_identity: bool) -> str:
    """Cuál de los dos mecanismos de llegada honesta tiene una familia, o ninguno.

    El orden importa: una familia que deriva las anclas del estado vivo no necesita además la comprobación de
    identidad (es la de GI), y una que no las deriva la necesita (es la del opioide).
    """
    if bool(anchors_reads_the_live_state) and not bool(declares_arrival_identity):
        return ARRIVAL_DERIVED_FROM_THE_LIVE_STATE
    if bool(declares_arrival_identity):
        return ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT
    return NO_HONEST_ARRIVAL_MECHANISM


def live_shadow_eligible(*, anchors_reads_the_live_state: bool, declares_arrival_identity: bool,
                         maps_beyond_the_universal_treatment: bool) -> bool:
    """Si una familia PUEDE correr en sombra viva de forma honesta. Conjuntiva y por omisión negativa.

    Hacen falta las dos cosas: un mecanismo de llegada (cualquiera de los dos) y al menos un escritor del
    tratamiento propio de la familia. Una familia que sólo mapea oxígeno produciría divergencias que parecen un
    error del núcleo y son un escritor ausente.
    """
    mechanism = arrival_mechanism(anchors_reads_the_live_state=anchors_reads_the_live_state,
                                  declares_arrival_identity=declares_arrival_identity)
    return mechanism != NO_HONEST_ARRIVAL_MECHANISM and bool(maps_beyond_the_universal_treatment)


def live_family_audit(*, declared_live: Sequence[str], evidence: Mapping[str, Mapping[str, Any]]) -> dict:
    """La auditoría de la sombra en vivo: qué familias la declaran, cuáles la merecen por evidencia, y la diferencia.

    `evidence` es, por familia, `{"anchors_reads_the_live_state": bool, "declares_arrival_identity": bool,
    "maps": (...)}`, medido del código por el llamador. Las dos listas de la diferencia son el control negativo:
    `declared_but_not_eligible` tiene que estar vacía siempre, porque una familia que la tiene correría un paciente
    de referencia bajo el nombre de otro; `eligible_but_not_declared` es trabajo autorizable, no un defecto.
    """
    rows, eligible = {}, []
    for family in sorted(dict(evidence)):
        found = dict(dict(evidence)[family])
        maps = _names(found.get("maps") or ())
        beyond = bool(maps - {UNIVERSAL_TREATMENT})
        ok = live_shadow_eligible(
            anchors_reads_the_live_state=bool(found.get("anchors_reads_the_live_state")),
            declares_arrival_identity=bool(found.get("declares_arrival_identity")),
            maps_beyond_the_universal_treatment=beyond)
        rows[family] = {
            "arrival_mechanism": arrival_mechanism(
                anchors_reads_the_live_state=bool(found.get("anchors_reads_the_live_state")),
                declares_arrival_identity=bool(found.get("declares_arrival_identity"))),
            "maps_beyond_the_universal_treatment": beyond,
            "maps": sorted(maps),
            "eligible": ok,
            "declared_live": family in _names(declared_live)}
        if ok:
            eligible.append(family)
    declared = _names(declared_live)
    return {"families": rows, "eligible": sorted(eligible),
            "declared_live": sorted(declared),
            "declared_but_not_eligible": sorted(declared - set(eligible)),
            "eligible_but_not_declared": sorted(set(eligible) - declared)}


# -- el radio de alcance de una promoción ------------------------------------------------------------------------

#: Lo que una promoción NO es: gratis. Promover una variable hace que todo módulo que lea su clave del observable
#: empiece a leer un valor derivado del núcleo común. Esto mide ese radio; no juzga si es aceptable.
REACH_FIELDS = ("modules", "sites")


def promotion_reach(variable: str, *, observable_key: Mapping[str, str],
                    footprint: Mapping[str, Mapping[str, int]]) -> dict:
    """El radio de alcance de promover UNA variable: la clave del observable que mueve, y cuántos módulos y sitios
    de la raíz la nombran. Los conteos los mide el llamador (este módulo no lee archivos).

    `unknown` es verdadero cuando la variable no tiene clave declarada o no se midió su huella: entonces el radio
    **no** es cero, es desconocido, y eso es lo que se reporta. Un radio desconocido nunca se lee como «no afecta a
    nadie».
    """
    key = str(dict(observable_key).get(str(variable), "")) or None
    measured = dict(dict(footprint).get(key or "", {})) if key else {}
    known = bool(key) and all(name in measured for name in REACH_FIELDS)
    return {"variable": str(variable), "observable_key": key, "unknown": not known,
            "modules": int(measured["modules"]) if known else None,
            "sites": int(measured["sites"]) if known else None,
            "free": bool(known and int(measured["modules"]) == 0)}


def reach_problems(reaches: Sequence[Mapping[str, Any]]) -> list:
    """Por qué un conjunto de radios no sirve para decidir: un radio desconocido, o un radio de cero módulos (que
    para una variable que el residente ve significa que la medición está mal, no que la promoción sea inocua)."""
    problems = []
    for reach in reaches:
        found = dict(reach)
        if found.get("unknown"):
            problems.append(f"reach_unknown:{found.get('variable')}")
        elif found.get("free"):
            problems.append(f"reach_measured_as_zero_modules:{found.get('variable')}")
    return problems


# -- el mapa por capacidad ---------------------------------------------------------------------------------------

def capabilities(*, granted_domain: Sequence[str], ownership: Mapping[str, str],
                 live_families: Sequence[str], adapter_families: Sequence[str],
                 layer_sources: Sequence[str], lineage_certified: bool,
                 pair_arming_conditions: Sequence[str], pair_grant_registry: Mapping[str, Any],
                 pair_faculty_approval: Mapping[str, str], pair_granted_token: str,
                 routed_readers: Sequence[str], common_view_readers: Sequence[str],
                 unrouted_consequential: Sequence[str], frozen_by_the_closure: Sequence[str],
                 unread_modules: Mapping[str, str] = MappingProxyType({}),
                 live_audit: Mapping[str, Any] | None = None,
                 modules: Mapping[str, str] = MappingProxyType({})) -> tuple:
    """El mapa por capacidad, construido SÓLO de las declaraciones que el llamador inyecta.

    `unread_modules` es el inventario de módulos de la Fase 3 que existen y que ningún ejecutable registrado lee:
    cada uno con la frase de qué es. Se pasan por nombre para que un módulo nuevo tenga que declararse, en vez de
    aparecer (o desaparecer) por una expresión regular.

    `live_audit` es el resultado de `live_family_audit`, si el llamador lo midió: entonces las dos condiciones de la
    ampliación de la sombra en vivo se reportan MEDIDAS, familia por familia, en vez de por omisión.

    `modules` es, por capacidad, el archivo donde vive. Lo pone el llamador a propósito: este módulo no conoce los
    nombres de archivo de la capa, y por eso no aparece en ninguna de sus auditorías textuales.
    """
    sources = _names(layer_sources)
    live = _names(live_families)
    adapters = _names(adapter_families)
    where = {str(key): str(value) for key, value in dict(modules).items()}

    def module_of(capability_id: str) -> str:
        return where.get(capability_id, "")

    audit = dict(live_audit or {})
    # Las familias que NO corren en sombra viva: todas las que tienen adaptador menos las declaradas vivas. La lista
    # de la auditoría manda cuando el llamador la midió; si no, la declaración del puente.
    declared = _names(audit.get("declared_live")) or _names(live_families)
    offline = sorted(set(adapters) - set(declared))
    audited = dict(audit.get("families") or {})
    with_a_mechanism = sorted(name for name in offline
                              if dict(audited.get(name) or {}).get("arrival_mechanism")
                              not in (None, NO_HONEST_ARRIVAL_MECHANISM))
    with_a_writer = sorted(name for name in offline
                           if dict(audited.get(name) or {}).get("maps_beyond_the_universal_treatment") is True)
    pair_blocked = (not dict(pair_grant_registry)) or (
        str(pair_granted_token) not in {str(value) for value in dict(pair_faculty_approval).values()})
    rows = [
        Capability(
            "shadow_bridge", "el núcleo corre junto al motor en un encuentro vivo, sin autoridad",
            WIRED_SHADOW_ONLY, module_of("shadow_bridge"), module_of("shadow_bridge") in sources,
            f"ampliar la sombra en vivo a las familias que hoy sólo corren en replay ({sorted(adapters - live)})",
            (Condition("arrival_mapping_per_family", ENGINEERING_REQUIRED,
                       bool(offline) and with_a_mechanism == offline,
                       "cada familia no viva necesita uno de los dos mecanismos de llegada honesta (derivar las "
                       "anclas del estado vivo, o rechazar visiblemente otra llegada); con mecanismo hoy: "
                       f"{with_a_mechanism} de {offline}"),
             Condition("treatment_writers_per_family", ENGINEERING_REQUIRED,
                       bool(offline) and with_a_writer == offline,
                       "el tratamiento que define el manejo correcto de cada familia no tiene escritor común: "
                       "una sombra donde el residente trata y el paciente en sombra no responde parece un error "
                       f"del núcleo y es un escritor ausente; con escritor propio hoy: {with_a_writer} de {offline}"),
             Condition("faculty_decision_to_widen_the_live_shadow", FACULTY_DECISION_REQUIRED, False,
                       "un mapeo de llegada certificado para otra familia es una decisión metodológica, no un "
                       "cambio de cableado"))),
        Capability(
            "gi_pressure_authority", "la presión de los dos casos de GI la escribe el núcleo común",
            WIRED_WITH_DEVELOPMENT_AUTHORITY if lineage_certified else DORMANT_NOT_ACTIVABLE,
            module_of("gi_pressure_authority"), module_of("gi_pressure_authority") in sources,
            "mantenerla; su ampliación a otra variable es el paso de promoción, no éste",
            (Condition("lineage_certified", CERTIFICATION_REQUIRED, bool(lineage_certified),
                       "la compuerta exige un núcleo activo CERTIFIED; con el candidato en CANDIDATE la corrida "
                       "ordinaria de desarrollo no abre nada, y eso es la compuerta funcionando"),)),
        Capability(
            "gi_norepinephrine_authority",
            "la norepinefrina a tasa absoluta explícita mueve la presión por la vía del tono común",
            WIRED_WITH_DEVELOPMENT_AUTHORITY if lineage_certified else DORMANT_NOT_ACTIVABLE,
            module_of("gi_norepinephrine_authority"), module_of("gi_norepinephrine_authority") in sources,
            "resolver las limitaciones abiertas (continuación sin tasa, órdenes compuestas de titulación)",
            (Condition("lineage_certified", CERTIFICATION_REQUIRED, bool(lineage_certified),
                       "la misma compuerta de diez condiciones"),
             Condition("bare_continuation_semantics", FACULTY_DECISION_REQUIRED, False,
                       "«Continue norepinephrine» sin tasa falla cerrado hoy: aceptarlo como no-op es una "
                       "decisión docente"))),
        Capability(
            "common_consciousness", "la consciencia del núcleo común escribe el estado mental que el residente ve",
            DORMANT_NOT_ACTIVABLE, module_of("common_consciousness"), module_of("common_consciousness") in sources,
            "enrutar los lectores consecuentes y resolver la lectura docente de la consciencia",
            (Condition("overlay_isolation_proven", ENGINEERING_REQUIRED, not _names(common_view_readers),
                       f"la superposición existe y ningún lector consume la palabra común: "
                       f"{len(_names(routed_readers))} lectores enrutados y "
                       f"{len(_names(common_view_readers))} con vista común"),
             Condition("image_readers_routed", ENGINEERING_REQUIRED,
                       not (_names(unrouted_consequential) - _names(frozen_by_the_closure)),
                       "los lectores consecuentes de imagen y apariencia no están enrutados y bloquean cualquier "
                       "mapeo al campo vivo"),
             Condition("engine_readers_amended", PHASE2_AMENDMENT_REQUIRED,
                       not _names(frozen_by_the_closure),
                       "los lectores del motor (elegibilidad de órdenes y resultado del alta) viven en una fuente "
                       "del congelamiento de calibración: enrutarlos mueve un digesto del cierre"),
             Condition("consciousness_reading_decided", FACULTY_DECISION_REQUIRED, False,
                       "conviven varias lecturas de consciencia y cuál rige es una decisión docente abierta "
                       "(`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`)"))),
        Capability(
            "gi_pair_site", "el sitio de autoridad del par presión + consciencia",
            DORMANT_NOT_ACTIVABLE if pair_blocked else NOT_WIRED,
            module_of("gi_pair_site"), module_of("gi_pair_site") in sources,
            "ninguno: está construido y no es armable; armarlo es un acto docente",
            (Condition("pair_grant_registered", FACULTY_DECISION_REQUIRED, False,
                       f"de las {len(_names(pair_arming_conditions))} condiciones de armado, el registro de "
                       f"concesiones del par está vacío"),
             Condition("faculty_approval_grants_the_domain", FACULTY_DECISION_REQUIRED, False,
                       f"la aprobación docente del dominio dice {sorted(set(dict(pair_faculty_approval).values()))}"))),
    ]
    for module, what in sorted(dict(unread_modules).items()):
        rows.append(Capability(
            f"unread::{module}", what, BUILT_BUT_UNREAD, module, module in sources,
            "declararlo en la capa antes de que algo ejecutable lo lea",
            (Condition("in_the_layer_digest", ENGINEERING_REQUIRED, module in sources,
                       "un módulo que la autoridad llegue a leer tiene que estar en `LAYER_SOURCES`, porque el "
                       "digesto de la capa es la identidad del código que produjo cada artefacto"),
             Condition("faculty_decision_to_wire_it", FACULTY_DECISION_REQUIRED, False,
                       "cablearlo cambia lo que el simulador calcula: es una decisión docente"))))
    return tuple(rows)


def blockers_for(capability_id: str, rows: Sequence[Capability]) -> tuple:
    """Las condiciones que faltan para UNA capacidad, en orden. Una capacidad desconocida no devuelve «nada falta»:
    devuelve una condición de ingeniería que dice que no está en el mapa."""
    for row in rows:
        if row.capability_id == str(capability_id):
            return row.missing
    return (Condition("capability_is_not_in_the_map", ENGINEERING_REQUIRED, False,
                      f"{capability_id!r} no es una capacidad declarada: declararla es el primer paso"),)


def summary(rows: Sequence[Capability], variable_map: Mapping[str, Mapping] | None = None) -> dict:
    """Las cuentas del mapa. Nada aquí es una aprobación: es un conteo."""
    by_state = {state: sum(1 for row in rows if row.state == state) for state in STATES}
    missing = [condition for row in rows for condition in row.missing]
    counts = {
        "capabilities": len(rows),
        "capabilities_by_state": by_state,
        "capabilities_blocked_by_a_decision": sum(1 for row in rows if row.blocked_by_a_decision),
        "missing_conditions": len(missing),
        "missing_by_kind": {kind: sum(1 for condition in missing if condition.kind == kind)
                            for kind in CONDITION_KINDS},
    }
    if variable_map is not None:
        counts["variables"] = len(dict(variable_map))
        counts["variables_by_state"] = {
            state: sum(1 for entry in dict(variable_map).values() if entry.get("state") == state)
            for state in STATES}
    return counts
