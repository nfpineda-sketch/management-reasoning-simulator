"""FD-P9-02: la concesión de desarrollo del RELLENO CAPILAR, construida y **no activada**
(vigente: ``GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2``; la versión 1 sigue registrada, superada y legible).

*[FD-A8-01, 2026-12-31: la versión 1 nombraba ``PHASE2_AMENDMENT_7`` (``091a6445…``) y se quedó **tres**
re-ligaciones atrás mientras las otras tres concesiones —presión, norepinefrina y el par— se re-ligaban en cada
una. La versión 2 es un **re-ligado puro de linaje** sobre el miembro activo, ``PHASE2_AMENDMENT_8``: no muta la
versión 1, no activa nada, no cierra ninguna condición y no toca la condición ``certified`` de la compuerta.]*

QUÉ AUTORIZA ESTE MÓDULO. El mandato docente del 2026-12-29 (punto 3) manda «**preparar desde ahora** la concesión de
desarrollo del relleno capilar para los dos casos de hemorragia digestiva» y añade que «podrá activarse en el entorno
de desarrollo cuando estén satisfechas las condiciones de certificación, aislamiento, trazabilidad y aprobación
clínica correspondientes» y que «**no esperes a esa activación para construir y verificar el cableado completo**».
Esto es esa concesión: el registro entero, inmutable y con huella, con todo lo que ligaría, y con su estado declarado
``PREPARED_NOT_ACTIVE``. **No activa nada y no puede activar nada**: ``permits()`` devuelve ``False`` siempre, y lo
hace por dos vías independientes —el estado de la concesión y las condiciones de activación pendientes—, cada una de
las cuales basta por sí sola.

CÓMO ESTÁ ESCRITA. Como las dos concesiones vivas que ya existen (``runtime_pressure_grant`` y ``runtime_ne_grant``):
sólo datos, sin importar nada del repositorio —a propósito, para que nada pueda alcanzar el registro a través de ella—,
un cuerpo congelado, su huella fijada en este mismo archivo y un guardián de importación que se niega si el cuerpo
cambió. Una concesión no se edita nunca: otro cuerpo es otra versión.

QUÉ LIGA. La familia (``gi_bleed``), los dos casos (``gi_bleed_57m``, ``gi_bleed_72f``), el observable (el relleno
capilar: ``crt`` en la aplicación, ``crt_s`` en el núcleo) con sus dos etiquetas derivadas, el entorno, la ventana, el
linaje del núcleo común, la instantánea de parámetros —que **no existe**, y por eso viaja declarada como no
aprobada—, el lector de órdenes y, lo que ninguna concesión anterior tuvo que decir, **qué hace con la compuerta del
estado mental**.

QUÉ NO CONCEDE, dicho y no omitido: la consciencia, el ``mental_status``, el colapso, lo terminal, la presión, el
pulso, la oxigenación, el lactato, la hemoglobina, la producción, el despliegue a residentes, el piloto y cualquier
validación clínica o educativa.
"""
from __future__ import annotations

import hashlib
import json
from types import MappingProxyType
from typing import Any, Mapping, Sequence

MODULE_VERSION = "P9-02"

GRANT_KIND = "FACULTY_GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT"
#: La clase que un fijador de prueba lleva para que NUNCA sea cargable, igual que en la concesión de presión.
TEST_ONLY_FIXTURE_KIND = "TEST_ONLY_PERFUSION_GRANT_FIXTURE"
GRANT_ID = "GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V1"
GRANT_VERSION = 1
AUTHORITY_MODE = "PERFUSION_ONLY"
#: **El estado, y es lo que la distingue de las dos concesiones vivas.** Está preparada, no activa. Mientras éste sea
#: su estado, ``permits()`` se niega por este solo motivo, aunque todo lo demás encajara.
STATUS_PREPARED = "PREPARED_NOT_ACTIVE_PENDING_CERTIFICATION_ISOLATION_TRACEABILITY_AND_CLINICAL_APPROVAL"
#: El estado que una concesión activada llevaría. **Ninguna versión registrada lo lleva hoy.**
STATUS_ACTIVE = "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT"
PURPOSE = "DEVELOPMENT_AUTHORITY_EXPERIMENT_ONLY"

#: El dominio: **un** campo, el número del relleno capilar, con el nombre que la aplicación le da.
DOMAIN = ("crt",)
#: El nombre del mismo observable en el núcleo común. Los dos nombres difieren y por eso viajan los dos.
CORE_FIELD = "crt_s"
#: Las dos etiquetas que el motor heredado deriva del MISMO número y que la pantalla muestra a su lado. No son un
#: dominio aparte: son el mismo tejido dicho con palabras, y una escritura que mueva el número sin volver a derivarlas
#: deja en pantalla una palabra que describe otro paciente.
DERIVED_LABELS = ("peripheral_perfusion", "extremities")
#: Lo que esta concesión excluye EXPRESAMENTE, no por omisión. La presión está en la lista aunque la familia ya tenga
#: su propia autoridad de presión: esta concesión no la amplía ni la hereda.
EXCLUDED_DOMAINS = ("consciousness", "mental_status", "collapse", "terminal", "sbp", "dbp", "map", "pulse",
                    "oxygenation", "lactate", "hb")
FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
ENVIRONMENTS = ("development",)
WINDOW_MINUTES = 240

#: La instantánea de parámetros del relleno: **no existe**. La respuesta del relleno a los glóbulos difiere entre el
#: perfil comprometido y la instantánea de presión ratificada, que es la decisión D5 de la etapa 3B, no tomada. Un
#: hueco declarado es una condición de activación; un número inventado para rellenarlo sería un parámetro elegido sin
#: decisión docente, y aquí no se elige ninguno.
PERFUSION_SNAPSHOT_UNSET = "UNSET_NO_FACULTY_APPROVED_PERFUSION_SNAPSHOT"
#: El linaje del núcleo común que esta concesión nombraría: el mismo que la concesión de presión viva nombra en esta
#: rama. Su estado de certificación es `CANDIDATE`, y eso es exactamente una de las condiciones pendientes.
CORE_VERSION = "PHASE2_AMENDMENT_7"
CORE_DIGEST = "091a6445728dffd1e24a814acaf56d12a71dddb85e344195284a032d2600c8d7"
CORE_CERTIFICATION_TODAY = "CANDIDATE"
#: El sucesor del lector de órdenes que esta concesión exige: el **segundo** (el endurecimiento de las órdenes
#: vasoactivas), el mismo que la concesión de norepinefrina fija. Esta concesión **no** levanta ningún congelamiento.
READER_SHA256 = "39308bfd456f3b8443d9050bf9917ed3d7c47cd2a0086484dae113417b50d1c5"

#: Las dos concesiones que esta extendería, nombradas para decir que **no las muta ni las sustituye**.
EARLIER_PRESSURE_GRANT_ID = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11"
EARLIER_NE_GRANT_ID = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V9"

# -- qué hace con la compuerta del estado mental: el bloque que ninguna concesión anterior tuvo que escribir --------
#: El sitio exacto del acoplamiento, en el motor heredado.
MENTAL_GATE_SITE = "family_engine.py::_perfusion_is_recovered"
#: Lo que la concesión hace con él: ni concederlo ni cortarlo. **Restaurarlo.** La escritura del relleno deja el estado
#: de la compuerta exactamente en el que la trayectoria heredada le habría dejado, de modo que el único valor que la
#: corrección puede poner es el heredado: no elige, restaura. Por eso no es una autoridad sobre otro dominio.
ISOLATION_KIND = "GATE_NEUTRALITY_RESTORATION"
#: Y la relación fisiológica que **sigue existiendo**, dicha con su sitio: en el núcleo común el relleno y la
#: consciencia descienden del mismo gasto relativo, y ninguno de los dos lee al otro.
PHYSIOLOGICAL_RELATION = "COMMON_CORE_SHARED_UPSTREAM_OUTPUT_REL"

# -- las condiciones de activación, cada una con de quién es ------------------------------------------------------
TECHNICAL_CERTIFICATION = "TECHNICAL_CERTIFICATION"
FACULTY_OR_CLINICAL_APPROVAL = "FACULTY_OR_CLINICAL_APPROVAL"
#: Las condiciones que faltan para que esta concesión pudiera activarse, separadas por quién las cierra. Ninguna se da
#: por hecha y ninguna se cierra inventando una magnitud. Son datos: ``activation_problems()`` las recorre.
ACTIVATION_CONDITIONS: tuple = (
    MappingProxyType({
        "id": "CERTIFIED_ACTIVE_CORE_LINEAGE", "kind": TECHNICAL_CERTIFICATION, "satisfied": False,
        "what": f"el miembro de linaje que la concesión nombra ({CORE_VERSION}) tiene que estar CERTIFICADO",
        "today": f"está en {CORE_CERTIFICATION_TODAY}; la compuerta se niega por `phase2_digest`",
        "who_closes_it": "una certificación sobre un candidato inmutable, no una decisión"}),
    MappingProxyType({
        "id": "AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN", "kind": TECHNICAL_CERTIFICATION, "satisfied": False,
        "what": "la compuerta de autoridad tiene que admitir un dominio que no sea la presión",
        "today": "`runtime_authority.AUTHORITY_DOMAIN == ('sbp', 'dbp', 'map')`: un dominio de perfusión la hace "
                 "fallar por `authority_domain`, haga lo que haga este registro",
        "who_closes_it": "un cambio de la capa de autoridad, verificable y reversible"}),
    MappingProxyType({
        "id": "THE_LEGACY_REASSERTION_OF_THE_FIELD", "kind": TECHNICAL_CERTIFICATION, "satisfied": False,
        "what": "una re-aserción por minuto comprometido, porque el motor heredado vuelve a calcular el relleno",
        "today": "medido: el minuto siguiente borra el valor escrito, igual que pasaba con la presión",
        "who_closes_it": "la misma plomería que la presión ya tiene, aplicada a este campo"}),
    MappingProxyType({
        "id": "THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED", "kind": TECHNICAL_CERTIFICATION, "satisfied": False,
        "what": "el aislamiento de la compuerta del estado mental tiene que correr dentro de la transacción del turno",
        "today": "está construido y medido en la capa de la Fase 9, y no está cableado a ninguna autoridad",
        "who_closes_it": "el cableado, cuando exista una autoridad que escriba este dominio"}),
    MappingProxyType({
        "id": "FACULTY_APPROVED_PERFUSION_SNAPSHOT", "kind": FACULTY_OR_CLINICAL_APPROVAL, "satisfied": False,
        "what": "una instantánea de parámetros del relleno aprobada para desarrollo",
        "today": f"no existe ({PERFUSION_SNAPSHOT_UNSET}): la respuesta a los glóbulos difiere entre el perfil "
                 "comprometido y la instantánea de presión ratificada, que es la decisión D5 de la etapa 3B",
        "who_closes_it": "decisión docente; aquí no se elige ningún número"}),
    MappingProxyType({
        "id": "FACULTY_REVIEWED_TRAJECTORIES_WITH_THIS_OBSERVABLE", "kind": FACULTY_OR_CLINICAL_APPROVAL,
        "satisfied": False,
        "what": "una revisión docente de trayectorias con el relleno al mando",
        "today": "cero trayectorias revisadas con este observable como fuente",
        "who_closes_it": "decisión docente, sobre trayectorias ya certificadas"}),
    MappingProxyType({
        "id": "FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE", "kind": FACULTY_OR_CLINICAL_APPROVAL, "satisfied": False,
        "what": "una decisión docente sobre qué debe pasar con la compuerta de recuperación del estado mental",
        "today": "la restauración de neutralidad está construida y medida; que la neutralidad sea lo clínicamente "
                 "correcto —frente a dejar que el relleno común mueva la compuerta— no está decidido",
        "who_closes_it": "decisión docente; es juicio clínico, no plomería"}),
    MappingProxyType({
        "id": "FACULTY_DECISION_ON_THE_RENUNCIATION_TO_THE_SUCCESSIONS", "kind": FACULTY_OR_CLINICAL_APPROVAL,
        "satisfied": False,
        "what": "la renuncia a enrutar los lectores sellados que SÍ reciben bien el valor común",
        "today": "medido cuáles la admiten y cuáles no; la renuncia en sí es una decisión docente y arquitectónica",
        "who_closes_it": "decisión docente y arquitectónica"}),
)

#: Lo que una concesión de esta clase no puede afirmar en ninguna parte de su registro.
FORBIDDEN_CLAIMS = ("CLINICALLY_VALIDATED", "CLINICALLY_CALIBRATED", "PRODUCTION_APPROVED", "RESIDENT_APPROVED",
                    "CLINICALLY_APPROVED", "CONSCIOUSNESS_AUTHORITY_GRANTED", "MENTAL_STATUS_AUTHORITY_GRANTED",
                    "TERMINAL_AUTHORITY_GRANTED", "PERFUSION_DOSE_RESPONSE_VALIDATED",
                    "EDUCATIONALLY_VALIDATED")

NOT_GRANTED = ("production", "resident deployment", "the first pilot", "consciousness authority",
               "mental_status writes", "terminal semantics", "collapse authority", "clinical validation",
               "educational validation", "a perfusion parameter snapshot", "a new calibration",
               "any pressure domain", "any other observable", "source control", "pump-limited families",
               "a reader succession", "scoring", "a resident-visible change of any kind")

# -- los nombres de cada negativa (una negativa sin nombre no se puede probar sola) --------------------------------
NOT_A_GRANT = "NOT_A_PERFUSION_GRANT"
TEST_ONLY_GRANT_NOT_LOADABLE = "TEST_ONLY_PERFUSION_GRANT_IS_NOT_LOADABLE"
WRONG_KIND = "WRONG_PERFUSION_GRANT_KIND"
WRONG_MODE = "PERFUSION_GRANT_MODE_IS_NOT_PERFUSION_ONLY"
WRONG_PURPOSE = "PERFUSION_GRANT_PURPOSE_IS_NOT_DEVELOPMENT_ONLY"
NOT_PREPARED = "PERFUSION_GRANT_STATUS_IS_NOT_THE_PREPARED_ONE"
IS_NOT_ACTIVE = "PERFUSION_GRANT_IS_PREPARED_AND_NOT_ACTIVE"
DOMAIN_NOT_PERFUSION = "PERFUSION_GRANT_DOMAIN_IS_NOT_EXACTLY_CRT"
CORE_FIELD_WRONG = "PERFUSION_GRANT_DOES_NOT_BRIDGE_THE_TWO_NAMES_OF_THE_OBSERVABLE"
LABELS_WRONG = "PERFUSION_GRANT_DOES_NOT_BIND_THE_TWO_DERIVED_LABELS"
EXCLUSION_MISSING = "PERFUSION_GRANT_DOES_NOT_EXCLUDE_EVERY_DOMAIN_IT_MUST_EXCLUDE"
EXCLUSION_OVERLAPS = "PERFUSION_GRANT_EXCLUDES_A_DOMAIN_IT_ALSO_GRANTS"
FAMILY_MISMATCH = "PERFUSION_GRANT_IS_FOR_ANOTHER_FAMILY"
CASE_NOT_NAMED = "PERFUSION_GRANT_DOES_NOT_NAME_THIS_CASE"
ENVIRONMENT_NOT_NAMED = "PERFUSION_GRANT_DOES_NOT_NAME_THIS_ENVIRONMENT"
WINDOW_WRONG = "PERFUSION_GRANT_WINDOW_IS_NOT_THE_PREDEFINED_LIMIT"
SNAPSHOT_WRONG = "PERFUSION_GRANT_NAMES_A_PERFUSION_SNAPSHOT_NO_FACULTY_DECISION_APPROVED"
CORE_MISMATCH = "PERFUSION_GRANT_NAMES_ANOTHER_CORE_LINEAGE"
READER_WRONG = "PERFUSION_GRANT_NAMES_ANOTHER_READER_SUCCESSOR"
MENTAL_GATE_WRONG = "PERFUSION_GRANT_DOES_NOT_SAY_WHAT_IT_DOES_WITH_THE_MENTAL_STATUS_GATE"
MENTAL_GATE_CLAIMS_AUTHORITY = "PERFUSION_GRANT_CLAIMS_AUTHORITY_OVER_THE_MENTAL_STATUS_GATE"
RELATION_REMOVED = "PERFUSION_GRANT_REMOVES_THE_PHYSIOLOGICAL_RELATION_INSTEAD_OF_ISOLATING_THE_TRIGGER"
COHERENCE_WRONG = "PERFUSION_GRANT_DOES_NOT_BIND_ONE_COHERENT_SOURCE_FOR_THE_NUMBER_AND_ITS_WORDS"
FAILURE_POLICY_WRONG = "PERFUSION_GRANT_FAILURE_POLICY_ALLOWS_A_SILENT_FALLBACK"
EARLIER_GRANT_MUTATED = "PERFUSION_GRANT_CLAIMS_TO_MUTATE_OR_REPLACE_AN_EARLIER_GRANT"
NOT_GRANTED_INCOMPLETE = "PERFUSION_GRANT_DOES_NOT_LIST_EVERY_THING_IT_DOES_NOT_GRANT"
ACTIVATION_CONDITIONS_WRONG = "PERFUSION_GRANT_DOES_NOT_CARRY_ITS_ACTIVATION_CONDITIONS"
ACTIVATION_CLAIMED_SATISFIED = "PERFUSION_GRANT_CLAIMS_AN_ACTIVATION_CONDITION_NO_ONE_SATISFIED"
FINGERPRINT_MISMATCH = "PERFUSION_GRANT_FINGERPRINT_DOES_NOT_MATCH_ITS_BODY"
FINGERPRINT_NOT_PINNED = "PERFUSION_GRANT_FINGERPRINT_IS_NOT_THE_PINNED_ONE"
FORBIDDEN_CLAIM = "PERFUSION_GRANT_CARRIES_A_CLAIM_NO_FACULTY_DECISION_GRANTED"
NO_DECISION = "PERFUSION_GRANT_HAS_NO_DECISION_REFERENCE"
NOT_IN_REGISTRY_ID = "PERFUSION_GRANT_ID_OR_VERSION_IS_NOT_THE_REGISTERED_ONE"
RUN_DIMENSION_NOT_NAMED = "THE_RUN_DOES_NOT_NAME_EVERY_DIMENSION_THE_PERFUSION_GRANT_BINDS"
#: Una versión que otra posterior reemplazó no abre una sesión nueva, y se niega por su propio nombre.
SUPERSEDED_FOR_NEW_SESSIONS = "PERFUSION_GRANT_IS_SUPERSEDED_AND_CANNOT_OPEN_A_NEW_SESSION"
#: Cada condición de activación pendiente se niega por su propio nombre.
ACTIVATION_PENDING = "PERFUSION_GRANT_ACTIVATION_CONDITION_PENDING"

#: Toda negativa que este módulo sabe dar. Una prueba recorre esta tupla y comprueba que cada una muerde sola.
REFUSALS = (NOT_A_GRANT, TEST_ONLY_GRANT_NOT_LOADABLE, WRONG_KIND, WRONG_MODE, WRONG_PURPOSE, NOT_PREPARED,
            IS_NOT_ACTIVE, DOMAIN_NOT_PERFUSION, CORE_FIELD_WRONG, LABELS_WRONG, EXCLUSION_MISSING,
            EXCLUSION_OVERLAPS, FAMILY_MISMATCH, CASE_NOT_NAMED, ENVIRONMENT_NOT_NAMED, WINDOW_WRONG, SNAPSHOT_WRONG,
            CORE_MISMATCH, READER_WRONG, MENTAL_GATE_WRONG, MENTAL_GATE_CLAIMS_AUTHORITY, RELATION_REMOVED,
            COHERENCE_WRONG, FAILURE_POLICY_WRONG, EARLIER_GRANT_MUTATED, NOT_GRANTED_INCOMPLETE,
            ACTIVATION_CONDITIONS_WRONG, ACTIVATION_CLAIMED_SATISFIED, FINGERPRINT_MISMATCH, FINGERPRINT_NOT_PINNED,
            FORBIDDEN_CLAIM, NO_DECISION, NOT_IN_REGISTRY_ID, RUN_DIMENSION_NOT_NAMED,
            SUPERSEDED_FOR_NEW_SESSIONS, ACTIVATION_PENDING)


def _canonical(value: Any) -> str:
    return json.dumps(_plain(value), sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def _plain(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def fingerprint_of(body: Mapping) -> str:
    """El SHA-256 del cuerpo canónico de la concesión (todo campo menos su propia huella)."""
    return hashlib.sha256(_canonical({key: value for key, value in dict(body).items()
                                      if key != "fingerprint"}).encode("utf-8")).hexdigest()


_BODY = {
    "kind": GRANT_KIND, "grant_id": GRANT_ID, "grant_version": GRANT_VERSION, "status": STATUS_PREPARED,
    "purpose": PURPOSE, "authority_mode": AUTHORITY_MODE,
    "family": FAMILY, "cases": CASES, "environments": ENVIRONMENTS,
    "observable": {"application_field": DOMAIN[0], "core_field": CORE_FIELD, "unit": "s",
                   "displayed_decimals": 1,
                   "the_two_names_differ": True,
                   "derived_labels": DERIVED_LABELS},
    "domain": DOMAIN, "excluded_domains": EXCLUDED_DOMAINS,
    "coherent_source": {
        "one_value_feeds": ("the number", "peripheral_perfusion", "extremities", "the trend", "the record"),
        "labels_are_rederived_from_the_displayed_number": True,
        "the_full_legacy_derivation_is_reproduced_including_its_hysteresis_band": True,
        "a_number_of_one_engine_with_a_label_of_the_other_is_refused_by_name": True,
        "ladder_and_band_provenance": ("los cinco cortes de perfusión, los dos de extremidades, el recorte [2, 8] y "
                                       "la banda de 0,75 s vienen de `family_engine._surface`: son del motor "
                                       "heredado, no del núcleo común, y no están validados clínicamente"),
    },
    "mental_status_gate": {
        "site": MENTAL_GATE_SITE,
        "the_gate_reads_the_refill": True,
        "authority_over_consciousness": False,
        "writes_mental_status": False,
        "isolation": ISOLATION_KIND,
        "what_the_isolation_does": ("la escritura del relleno deja el estado de la compuerta exactamente en el que la "
                                    "trayectoria heredada le habría dejado: el único valor que la corrección puede "
                                    "poner es el heredado, de modo que restaura y no elige"),
        "the_restoration_can_only_restore_never_choose": True,
        "the_physiological_relation_is_removed": False,
        "physiological_relation": PHYSIOLOGICAL_RELATION,
        "where_the_relation_lives": ("en el núcleo común: el relleno sale del déficit de gasto y la consciencia de la "
                                     "presión, de la saturación o del canal sistémico F; ninguno lee al otro, y los "
                                     "dos descienden del mismo gasto relativo"),
        "an_implicit_grant_over_another_domain_is_refused": True,
    },
    "window": {"max_minute": WINDOW_MINUTES, "basis": "el mismo límite de tiempo predefinido del experimento (FD-AUTH-07)"},
    "perfusion_snapshot": {"id": PERFUSION_SNAPSHOT_UNSET, "faculty_status": "NOT_APPROVED",
                           "why_it_is_unset": ("la respuesta del relleno a los glóbulos difiere entre el perfil "
                                               "comprometido y la instantánea de presión ratificada: es la decisión "
                                               "D5 de la etapa 3B y no se toma aquí"),
                           "no_magnitude_was_chosen_here": True},
    "core_lineage": {"version_id": CORE_VERSION, "digest": CORE_DIGEST,
                     "certification_today": CORE_CERTIFICATION_TODAY},
    "reader": {"sha256": READER_SHA256, "succession": "el segundo sucesor, el del endurecimiento de las órdenes "
                                                      "vasoactivas", "this_grant_lifts_no_freeze": True},
    "failure_policy": {"before_the_first_commit": "EXPERIMENT_HALTED_AND_THE_LEGACY_ENCOUNTER_IS_UNCHANGED",
                       "after_the_first_commit": "INVALID_FOR_CONTINUATION",
                       "silent_fallback_to_the_legacy_engine": False,
                       "silent_fallback_to_the_pressure_grant": False,
                       "a_write_the_coherence_gate_refuses": "PERMANENT_FAIL_CLOSED",
                       "is_patient_death": False},
    "extends": {"pressure_grant_id": EARLIER_PRESSURE_GRANT_ID, "norepinephrine_grant_id": EARLIER_NE_GRANT_ID,
                "mutates_an_earlier_grant": False, "supersedes_an_earlier_grant": False,
                "pressure_scope_unchanged": True},
    "activation_conditions": tuple(dict(item) for item in ACTIVATION_CONDITIONS),
    "not_granted": NOT_GRANTED,
    "decision_reference": ("docs/COLA_DECISIONES_AI_ADVISOR.md FD-P9-01 a FD-P9-10 (sobre el mandato docente del "
                           "2026-12-29, punto 3: preparar la concesión sin activarla)"),
    "issued_by_role": "development, pending faculty issue", "issued_on": "2026-12-29",
}
#: La huella fijada del cuerpo de arriba. Cambiar un byte de la concesión cambia este valor y el módulo deja de
#: importar: una concesión no se edita, se emite una versión nueva y se fija su huella.
GRANT_FINGERPRINT = "1a8d741bef4f19b22460baa7cf7ca3e1ed4c3b77702653df1410559665d8ea21"

GRANT: Mapping[str, Any] = _freeze({**_BODY, "fingerprint": fingerprint_of(_BODY)})


# -- versión 2: el MISMO alcance, re-ligado al miembro ACTIVO del linaje (PHASE2_AMENDMENT_8) ----------------------
# POR QUÉ. La versión 1 se emitió el 2026-12-29 nombrando el miembro de linaje que entonces era el activo
# (`PHASE2_AMENDMENT_7`, digesto `091a6445…`, el mismo que la concesión de presión nombraba en su versión 11). Desde
# entonces el linaje se movió **tres** veces —el candidato reparado de la séptima (`a6c97f4b…`), la composición de la
# puerta del listado histórico (`b941a298…`) y la octava enmienda (`ddb54618…`)— y las otras tres concesiones se
# re-ligaron en cada una: la de presión hasta la V14, la de norepinefrina hasta la V12 y el par hasta su sexta
# re-ligación. Ésta se quedó atrás en las tres, porque **nada la enumeraba**: su propio `grant_problems` compara el
# linaje contra la constante de su propio módulo, de modo que un puntero obsoleto es, por construcción, invisible
# desde dentro de la concesión. Una concesión no se edita nunca —otro cuerpo es otra versión—, así que el miembro
# activo llega como la VERSIÓN 2.
# QUÉ CONCEDE. **Nada nuevo.** El mismo observable (`crt` y sus dos etiquetas derivadas), los mismos dos casos, el
# mismo entorno, la misma ventana, la misma política de fallo, la misma restauración de neutralidad de la compuerta
# del estado mental y la misma instantánea de parámetros, que **sigue sin existir**. El estado sigue siendo
# `PREPARED_NOT_ACTIVE`, `permits()` sigue devolviendo `False` por tres vías independientes y las ocho condiciones de
# activación siguen declaradas `satisfied: False`: re-ligar **no cierra ninguna** y no toca la condición `certified`
# de la compuerta, que sigue negándose porque la octava enmienda está `CANDIDATE`.
# QUÉ SE MOVIÓ, dicho entero y sin omitir nada: el miembro de linaje y su digesto; los dos identificadores del bloque
# `extends`, porque las dos concesiones que esta extendería también se re-ligaron y nombrar sus versiones superadas
# sería el mismo defecto que esta versión repara; y **una sola frase**, la de la condición
# `CERTIFIED_ACTIVE_CORE_LINEAGE`, que cita entre paréntesis al miembro que la concesión nombra y por eso se
# re-deriva de él. La frase `today` de esa condición no cambia, porque sigue siendo cierta: el miembro activo está en
# `CANDIDATE` y la compuerta se niega por `phase2_digest`. Nada más del cuerpo se tocó.
GRANT_ID_V2 = "GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2"
GRANT_VERSION_V2 = 2
CORE_VERSION_V2 = "PHASE2_AMENDMENT_8"
CORE_DIGEST_V2 = "ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b"
#: Las versiones VIGENTES de las dos concesiones que ésta extendería, re-ligadas por la misma cadena de enmiendas.
EARLIER_PRESSURE_GRANT_ID_V2 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14"
EARLIER_NE_GRANT_ID_V2 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12"


def _conditions_bound_to(core_version: str) -> tuple:
    """Las MISMAS ocho condiciones, con la única frase que cita al miembro de linaje re-derivada de él.

    No se satisface ninguna, no se añade ni se quita ninguna y no se reescribe ninguna frase ``today``: lo único que
    se re-deriva es el paréntesis de ``CERTIFIED_ACTIVE_CORE_LINEAGE``, que nombra al miembro que la concesión liga.
    """
    out = []
    for item in ACTIVATION_CONDITIONS:
        row = dict(item)
        if row["id"] == "CERTIFIED_ACTIVE_CORE_LINEAGE":
            row["what"] = (f"el miembro de linaje que la concesión nombra ({core_version}) tiene que estar "
                           "CERTIFICADO")
        out.append(MappingProxyType(row))
    return tuple(out)


ACTIVATION_CONDITIONS_V2: tuple = _conditions_bound_to(CORE_VERSION_V2)
_BODY_V2 = {
    **{key: value for key, value in _BODY.items()
       if key not in ("grant_id", "grant_version", "core_lineage", "extends", "activation_conditions",
                      "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V2, "grant_version": GRANT_VERSION_V2,
    "core_lineage": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2,
                     "certification_today": CORE_CERTIFICATION_TODAY},
    "extends": {"pressure_grant_id": EARLIER_PRESSURE_GRANT_ID_V2,
                "norepinephrine_grant_id": EARLIER_NE_GRANT_ID_V2,
                "mutates_an_earlier_grant": False, "supersedes_an_earlier_grant": False,
                "pressure_scope_unchanged": True},
    "activation_conditions": tuple(dict(item) for item in ACTIVATION_CONDITIONS_V2),
    "lineage_rebind": {
        "of": GRANT_ID, "kind": "PURE_LINEAGE_REBIND",
        "from_core": {"version_id": CORE_VERSION, "digest": CORE_DIGEST},
        "to_core": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2},
        "lineage_members_crossed_without_a_rebind": ("PHASE2_AMENDMENT_7 (a6c97f4b…, el candidato reparado)",
                                                     "PHASE2_AMENDMENT_7 (b941a298…, la puerta del listado "
                                                     "histórico compuesta)",
                                                     "PHASE2_AMENDMENT_8 (ddb54618…, la enmienda nueva)"),
        "observable_unchanged": True, "cases_unchanged": True, "domain_unchanged": True,
        "environments_unchanged": True, "window_unchanged": True, "reader_unchanged": True,
        "policies_unchanged": True, "mental_status_gate_unchanged": True,
        "perfusion_snapshot_still_unset": True, "new_calibration": False, "new_authority": False,
        "status_unchanged": True, "activation_conditions_still_all_unsatisfied": True,
        "mutates_the_earlier_version": False, "widens_what_is_granted": False,
        "the_only_other_fields_that_moved": ("extends.pressure_grant_id", "extends.norepinephrine_grant_id",
                                             "activation_conditions[CERTIFIED_ACTIVE_CORE_LINEAGE].what"),
        "why_those_moved": ("las dos concesiones que ésta extendería se re-ligaron por la misma cadena de "
                            "enmiendas, y la frase de la condición del linaje cita entre paréntesis al miembro que "
                            "la concesión nombra: las tres se derivan del linaje y de nada más"),
        "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID,
        "the_gate_certified_condition_is_untouched": True,
        "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A8-01"},
    "decision_reference": ("docs/COLA_DECISIONES_AI_ADVISOR.md FD-P9-01 a FD-P9-10 (el alcance, sin cambios) y "
                           "FD-A8-01 (el núcleo común ganó PHASE2_AMENDMENT_8, así que la versión 2 liga el mismo "
                           "alcance sobre él)"),
    "issued_on": "2026-12-31",
}
#: La huella fijada del cuerpo de la versión 2. Igual que la de la 1: otro cuerpo sería otra versión.
GRANT_FINGERPRINT_V2 = "264f75ab2cf3ded01f8245800dc4a41055bc543a7e4f992d81661a3e87e49bd1"

GRANT_V2: Mapping[str, Any] = _freeze({**_BODY_V2, "fingerprint": fingerprint_of(_BODY_V2)})

GRANT_ID_V3 = "GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V3"
GRANT_VERSION_V3 = 3
CORE_VERSION_V3 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V3 = "49142180abd1d90bf5165261e6ff7c73b43fd55c5a85e2b87349aba8b1e52507"
EARLIER_PRESSURE_GRANT_ID_V3 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V15"
EARLIER_NE_GRANT_ID_V3 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V13"

ACTIVATION_CONDITIONS_V3: tuple = _conditions_bound_to(CORE_VERSION_V3)
_BODY_V3 = {
    **{key: value for key, value in _BODY_V2.items()
       if key not in ("grant_id", "grant_version", "core_lineage", "extends", "activation_conditions",
                      "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V3, "grant_version": GRANT_VERSION_V3,
    "core_lineage": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3,
                     "certification_today": CORE_CERTIFICATION_TODAY},
    "extends": {"pressure_grant_id": EARLIER_PRESSURE_GRANT_ID_V3,
                "norepinephrine_grant_id": EARLIER_NE_GRANT_ID_V3,
                "mutates_an_earlier_grant": False, "supersedes_an_earlier_grant": False,
                "pressure_scope_unchanged": True},
    "activation_conditions": tuple(dict(item) for item in ACTIVATION_CONDITIONS_V3),
    "lineage_rebind": {
        "of": GRANT_ID_V2, "kind": "PURE_LINEAGE_REBIND",
        "from_core": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2},
        "to_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
        "lineage_members_crossed_without_a_rebind": ("PHASE2_AMENDMENT_9",),
        "observable_unchanged": True, "cases_unchanged": True, "domain_unchanged": True,
        "environments_unchanged": True, "window_unchanged": True, "reader_unchanged": True,
        "policies_unchanged": True, "mental_status_gate_unchanged": True,
        "perfusion_snapshot_still_unset": True, "new_calibration": False, "new_authority": False,
        "status_unchanged": True, "activation_conditions_still_all_unsatisfied": True,
        "mutates_the_earlier_version": False, "widens_what_is_granted": False,
        "the_only_other_fields_that_moved": ("extends.pressure_grant_id", "extends.norepinephrine_grant_id",
                                             "activation_conditions[CERTIFIED_ACTIVE_CORE_LINEAGE].what"),
        "why_those_moved": ("las dos concesiones que ésta extendería se re-ligaron por la misma cadena de "
                            "enmiendas, y la frase de la condición del linaje cita entre paréntesis al miembro que "
                            "la concesión nombra: las tres se derivan del linaje y de nada más"),
        "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V2,
        "the_gate_certified_condition_is_untouched": True,
        "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A9-01"},
    "decision_reference": ("docs/COLA_DECISIONES_AI_ADVISOR.md FD-P9-01 a FD-P9-10 (el alcance, sin cambios) y "
                           "FD-A9-01 (el núcleo común ganó PHASE2_AMENDMENT_9, así que la versión 3 liga el mismo "
                           "alcance sobre él)"),
    "issued_on": "2027-01-02",
}
#: La huella fijada del cuerpo de la versión 2. Igual que la de la 1: otro cuerpo sería otra versión.
GRANT_FINGERPRINT_V3 = "15aa661bb3f23591d52f375ccb8172536f8505ecfe19ed4c225c2588bb9a57dd"

GRANT_V3: Mapping[str, Any] = _freeze({**_BODY_V3, "fingerprint": fingerprint_of(_BODY_V3)})

GRANT_ID_V4 = "GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V4"
GRANT_VERSION_V4 = 4
CORE_VERSION_V4 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V4 = "6bf12b26c3ef88536d9191005c70fc6cd07be8c1d2be5d0b0753bd982fc971c7"
EARLIER_PRESSURE_GRANT_ID_V4 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V16"
EARLIER_NE_GRANT_ID_V4 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V14"

ACTIVATION_CONDITIONS_V4: tuple = _conditions_bound_to(CORE_VERSION_V4)
_BODY_V4 = {
    **{key: value for key, value in _BODY_V3.items()
       if key not in ("grant_id", "grant_version", "core_lineage", "extends", "activation_conditions",
                      "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V4, "grant_version": GRANT_VERSION_V4,
    "core_lineage": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4,
                     "certification_today": CORE_CERTIFICATION_TODAY},
    "extends": {"pressure_grant_id": EARLIER_PRESSURE_GRANT_ID_V4,
                "norepinephrine_grant_id": EARLIER_NE_GRANT_ID_V4,
                "mutates_an_earlier_grant": False, "supersedes_an_earlier_grant": False,
                "pressure_scope_unchanged": True},
    "activation_conditions": tuple(dict(item) for item in ACTIVATION_CONDITIONS_V4),
    "lineage_rebind": {
        "of": GRANT_ID_V3, "kind": "PURE_LINEAGE_REBIND",
        "from_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
        "to_core": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
        "lineage_members_crossed_without_a_rebind": (),
        "observable_unchanged": True, "cases_unchanged": True, "domain_unchanged": True,
        "environments_unchanged": True, "window_unchanged": True, "reader_unchanged": True,
        "policies_unchanged": True, "mental_status_gate_unchanged": True,
        "perfusion_snapshot_still_unset": True, "new_calibration": False, "new_authority": False,
        "status_unchanged": True, "activation_conditions_still_all_unsatisfied": True,
        "mutates_the_earlier_version": False, "widens_what_is_granted": False,
        "the_only_other_fields_that_moved": ("extends.pressure_grant_id", "extends.norepinephrine_grant_id"),
        "why_those_moved": "las dos concesiones extendidas se re-ligaron al digesto reparado; la condición de linaje no cambia",
        "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V3,
        "the_gate_certified_condition_is_untouched": True,
        "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A9-01"},
    "decision_reference": ("docs/COLA_DECISIONES_AI_ADVISOR.md FD-P9-01 a FD-P9-10 (el alcance, sin cambios) y "
                           "FD-A9-01 (reparación de la vista histórica de la misma Enmienda 9, sin ampliar el alcance)"),
    "issued_on": "2027-01-02",
}
#: La huella fijada del cuerpo de la versión 4. Igual que la de la 1: otro cuerpo sería otra versión.
GRANT_FINGERPRINT_V4 = "151df444acf58133e971682cc41c5c2cc3c36ed6324dee7007f217eba296a0a9"

GRANT_V4: Mapping[str, Any] = _freeze({**_BODY_V4, "fingerprint": fingerprint_of(_BODY_V4)})

_SPECS: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"version": GRANT_VERSION, "fingerprint": GRANT_FINGERPRINT,
                                "status": STATUS_PREPARED, "snapshot_id": PERFUSION_SNAPSHOT_UNSET,
                                "core": (CORE_VERSION, CORE_DIGEST),
                                # Las dos concesiones que esta VERSIÓN nombra en su `extends`, leídas de su propia
                                # entrada y nunca de una constante del módulo: así una re-ligación posterior se
                                # juzga tan estrictamente como ésta y no puede aflojar la regla.
                                "earlier": (EARLIER_PRESSURE_GRANT_ID, EARLIER_NE_GRANT_ID),
                                "rebinds": None}),
    GRANT_ID_V2: MappingProxyType({"version": GRANT_VERSION_V2, "fingerprint": GRANT_FINGERPRINT_V2,
                                   "status": STATUS_PREPARED, "snapshot_id": PERFUSION_SNAPSHOT_UNSET,
                                   "core": (CORE_VERSION_V2, CORE_DIGEST_V2),
                                   "earlier": (EARLIER_PRESSURE_GRANT_ID_V2, EARLIER_NE_GRANT_ID_V2),
                                   "rebinds": (GRANT_ID, (CORE_VERSION, CORE_DIGEST))}),
    GRANT_ID_V3: MappingProxyType({"version": GRANT_VERSION_V3, "fingerprint": GRANT_FINGERPRINT_V3,
                                   "status": STATUS_PREPARED, "snapshot_id": PERFUSION_SNAPSHOT_UNSET,
                                   "core": (CORE_VERSION_V3, CORE_DIGEST_V3),
                                   "earlier": (EARLIER_PRESSURE_GRANT_ID_V3, EARLIER_NE_GRANT_ID_V3),
                                   "rebinds": (GRANT_ID_V2, (CORE_VERSION_V2, CORE_DIGEST_V2))}),
    GRANT_ID_V4: MappingProxyType({"version": GRANT_VERSION_V4, "fingerprint": GRANT_FINGERPRINT_V4,
                                   "status": STATUS_PREPARED, "snapshot_id": PERFUSION_SNAPSHOT_UNSET,
                                   "core": (CORE_VERSION_V4, CORE_DIGEST_V4),
                                   "earlier": (EARLIER_PRESSURE_GRANT_ID_V4, EARLIER_NE_GRANT_ID_V4),
                                   "rebinds": (GRANT_ID_V3, (CORE_VERSION_V3, CORE_DIGEST_V3))}),
})
#: El registro: dos versiones, las dos preparadas y ninguna activa. Sólo lectura.
REGISTERED_GRANTS: tuple = (GRANT, GRANT_V2, GRANT_V3, GRANT_V4)
GRANTS_BY_ID: Mapping[str, Mapping[str, Any]] = MappingProxyType({item["grant_id"]: item
                                                                  for item in REGISTERED_GRANTS})
#: Las versiones que una posterior reemplazó. Una versión superada no se borra ni se edita: sigue registrada y
#: legible, y lo que ligaba sigue verificándose bajo ella. Por configuración ordinaria no abre nada —y ésta, además,
#: nunca abrió nada, porque nació preparada y no activa.
SUPERSEDED: Mapping[str, Mapping[str, str]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"by": GRANT_ID_V2, "since": "2026-12-31",
                                "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_8",
                                "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A8-01"}),
    GRANT_ID_V2: MappingProxyType({"by": GRANT_ID_V3, "since": "2027-01-02",
                                  "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_9",
                                  "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A9-01"}),
    GRANT_ID_V3: MappingProxyType({"by": GRANT_ID_V4, "since": "2027-01-02", "why": "PURE_LINEAGE_REBIND_TO_A9_HISTORICAL_VIEW_REPAIR", "decision_reference": "A9 historical reconstruction repair"}),
})
LIVE_GRANT_ID = GRANT_ID_V4
LIVE_GRANT: Mapping[str, Any] = GRANT_V4
LIVE_GRANT_FINGERPRINT = GRANT_FINGERPRINT_V4
#: El miembro de linaje que la versión VIGENTE nombra. Quien necesite «el linaje de la concesión» lee esto y no una
#: constante de versión: escribir `CORE_VERSION` para decir «el vigente» es exactamente el pin que envejece solo y que
#: dejó esta concesión tres re-ligaciones atrás.
LIVE_CORE_VERSION = CORE_VERSION_V4
LIVE_CORE_DIGEST = CORE_DIGEST_V4
#: Las ocho condiciones de la versión VIGENTE. Las de la versión 1 siguen en `ACTIVATION_CONDITIONS`, sin tocar.
LIVE_ACTIVATION_CONDITIONS: tuple = ACTIVATION_CONDITIONS_V4


def registered_grant(grant_id: Any, fingerprint: Any = None) -> Mapping[str, Any] | None:
    """La concesión registrada de ese identificador (y, si se pide, de esa huella), o ``None``."""
    for item in REGISTERED_GRANTS:
        if item.get("grant_id") == grant_id and (fingerprint is None or item.get("fingerprint") == fingerprint):
            return item
    return None


def lineage_of(grant: Any) -> dict:
    """El miembro de linaje que una concesión nombra, como datos planos."""
    try:
        return dict(dict(grant).get("core_lineage") or {})
    except Exception:
        return {}


def activation_problems(assume_satisfied: Sequence[str] = ()) -> list:
    """Toda condición de activación pendiente, por su nombre. **Hoy nunca es vacía.**

    ``assume_satisfied`` existe para las pruebas y para el informe: permite dar por satisfechas todas menos una y
    comprobar que **la que queda muerde sola**. No satisface ninguna condición de verdad y no se lee de ningún
    entorno, archivo ni parámetro de la aplicación: es un argumento de un análisis, y la concesión registrada declara
    cada condición como no satisfecha en su propio cuerpo.
    """
    assumed = {str(name) for name in (assume_satisfied or ())}
    return [f"{ACTIVATION_PENDING}: {item['id']} ({item['kind']})"
            for item in LIVE_ACTIVATION_CONDITIONS
            if not item["satisfied"] and item["id"] not in assumed]


def grant_problems(grant: Any, *, case_id: str | None = None, environment: str | None = None,
                   family: str | None = None, domain: Sequence[str] | None = None,
                   snapshot_id: str | None = None, lineage: Mapping | None = None) -> list:
    """Toda razón por la que ``grant`` no es una concesión registrada que nombre esta corrida. Nunca lanza.

    Juzga el REGISTRO, no la activación: una lista vacía querría decir «es una concesión bien formada y registrada
    que nombra exactamente esta corrida», no «se puede activar». Eso último lo deciden, aparte,
    ``activation_problems()`` y el estado de la concesión, y ``permits()`` exige las tres cosas.
    """
    problems: list = []
    try:
        if not isinstance(grant, Mapping):
            return [NOT_A_GRANT]
        if grant.get("kind") == TEST_ONLY_FIXTURE_KIND:
            return [TEST_ONLY_GRANT_NOT_LOADABLE]
        text = _canonical(grant)
        for claim in FORBIDDEN_CLAIMS:
            if claim in text:
                problems.append(f"{FORBIDDEN_CLAIM}: {claim}")
        if grant.get("kind") != GRANT_KIND:
            problems.append(WRONG_KIND)
        if grant.get("authority_mode") != AUTHORITY_MODE:
            problems.append(WRONG_MODE)
        if grant.get("purpose") != PURPOSE:
            problems.append(WRONG_PURPOSE)
        if not str(grant.get("decision_reference") or "").strip():
            problems.append(NO_DECISION)
        spec = _SPECS.get(grant.get("grant_id"))
        if spec is None or grant.get("grant_version") != spec["version"] or isinstance(grant.get("grant_version"), bool):
            problems.append(NOT_IN_REGISTRY_ID)
            spec = _SPECS[GRANT_ID]
        if grant.get("status") != spec["status"]:
            problems.append(NOT_PREPARED)
        bound, excluded = tuple(grant.get("domain") or ()), tuple(grant.get("excluded_domains") or ())
        if bound != DOMAIN:
            problems.append(DOMAIN_NOT_PERFUSION)
        if domain is not None and tuple(domain) != DOMAIN:
            problems.append(DOMAIN_NOT_PERFUSION)
        observable = dict(grant.get("observable") or {})
        if observable.get("application_field") != DOMAIN[0] or observable.get("core_field") != CORE_FIELD:
            problems.append(CORE_FIELD_WRONG)
        if tuple(observable.get("derived_labels") or ()) != DERIVED_LABELS:
            problems.append(LABELS_WRONG)
        if not set(EXCLUDED_DOMAINS) <= set(excluded):
            problems.append(EXCLUSION_MISSING)
        if set(bound) & set(excluded):
            problems.append(EXCLUSION_OVERLAPS)
        if grant.get("family") != FAMILY or (family is not None and family != FAMILY):
            problems.append(FAMILY_MISMATCH)
        if tuple(grant.get("cases") or ()) != CASES:
            problems.append(CASE_NOT_NAMED)
        if case_id is not None and case_id not in tuple(grant.get("cases") or ()):
            problems.append(CASE_NOT_NAMED)
        if tuple(grant.get("environments") or ()) != ENVIRONMENTS or (
                environment is not None and environment not in tuple(grant.get("environments") or ())):
            problems.append(ENVIRONMENT_NOT_NAMED)
        window = dict(grant.get("window") or {})
        if window.get("max_minute") != WINDOW_MINUTES or isinstance(window.get("max_minute"), bool):
            problems.append(WINDOW_WRONG)
        snapshot = dict(grant.get("perfusion_snapshot") or {})
        if (snapshot.get("id") != spec["snapshot_id"] or snapshot.get("faculty_status") != "NOT_APPROVED"
                or snapshot.get("no_magnitude_was_chosen_here") is not True
                or (snapshot_id is not None and snapshot.get("id") != snapshot_id)):
            problems.append(SNAPSHOT_WRONG)
        core = dict(grant.get("core_lineage") or {})
        if (core.get("version_id"), core.get("digest")) != tuple(spec["core"]):
            problems.append(CORE_MISMATCH)
        if lineage is not None and (str(lineage.get("version_id")) != core.get("version_id")
                                    or str(lineage.get("digest")) != core.get("digest")):
            problems.append(CORE_MISMATCH)
        if dict(grant.get("reader") or {}).get("sha256") != READER_SHA256 or dict(
                grant.get("reader") or {}).get("this_grant_lifts_no_freeze") is not True:
            problems.append(READER_WRONG)
        gate = dict(grant.get("mental_status_gate") or {})
        if (gate.get("site") != MENTAL_GATE_SITE or gate.get("the_gate_reads_the_refill") is not True
                or gate.get("isolation") != ISOLATION_KIND
                or gate.get("the_restoration_can_only_restore_never_choose") is not True):
            problems.append(MENTAL_GATE_WRONG)
        if (gate.get("authority_over_consciousness") is not False or gate.get("writes_mental_status") is not False
                or gate.get("an_implicit_grant_over_another_domain_is_refused") is not True):
            problems.append(MENTAL_GATE_CLAIMS_AUTHORITY)
        if (gate.get("the_physiological_relation_is_removed") is not False
                or gate.get("physiological_relation") != PHYSIOLOGICAL_RELATION):
            problems.append(RELATION_REMOVED)
        coherent = dict(grant.get("coherent_source") or {})
        if (coherent.get("labels_are_rederived_from_the_displayed_number") is not True
                or coherent.get("the_full_legacy_derivation_is_reproduced_including_its_hysteresis_band") is not True
                or coherent.get("a_number_of_one_engine_with_a_label_of_the_other_is_refused_by_name") is not True):
            problems.append(COHERENCE_WRONG)
        policy = dict(grant.get("failure_policy") or {})
        if (policy.get("silent_fallback_to_the_legacy_engine") is not False
                or policy.get("silent_fallback_to_the_pressure_grant") is not False
                or policy.get("after_the_first_commit") != "INVALID_FOR_CONTINUATION"
                or policy.get("is_patient_death") is not False):
            problems.append(FAILURE_POLICY_WRONG)
        extends = dict(grant.get("extends") or {})
        if (extends.get("mutates_an_earlier_grant") is not False
                or extends.get("supersedes_an_earlier_grant") is not False
                or extends.get("pressure_scope_unchanged") is not True
                or (extends.get("pressure_grant_id"),
                    extends.get("norepinephrine_grant_id")) != tuple(spec["earlier"])):
            problems.append(EARLIER_GRANT_MUTATED)
        if not set(NOT_GRANTED) <= set(tuple(grant.get("not_granted") or ())):
            problems.append(NOT_GRANTED_INCOMPLETE)
        conditions = tuple(grant.get("activation_conditions") or ())
        if len(conditions) != len(ACTIVATION_CONDITIONS) or {dict(item).get("id") for item in conditions} != {
                item["id"] for item in ACTIVATION_CONDITIONS}:
            problems.append(ACTIVATION_CONDITIONS_WRONG)
        if any(dict(item).get("satisfied") is not False for item in conditions):
            problems.append(ACTIVATION_CLAIMED_SATISFIED)
        if grant.get("fingerprint") != fingerprint_of(grant):
            problems.append(FINGERPRINT_MISMATCH)
        if grant.get("fingerprint") != spec["fingerprint"]:
            problems.append(FINGERPRINT_NOT_PINNED)
    except Exception as error:
        problems.append(f"{NOT_A_GRANT}: {type(error).__name__}")
    return problems


def permits(*, case_id: str | None, environment: str | None, family: str | None, domain: Sequence[str],
            snapshot_id: str | None = None, lineage: Mapping | None = None,
            assume_satisfied: Sequence[str] = ()) -> tuple:
    """``(ok, reasons)``: ¿autoriza una concesión REGISTRADA exactamente esta corrida? **Hoy siempre ``False``.**

    Y se niega por tres vías independientes, cada una suficiente por sí sola: el registro
    (``grant_problems``), el estado de la concesión —que es ``PREPARED_NOT_ACTIVE``— y las condiciones de activación
    pendientes. Quitar una no abre la puerta.
    """
    if tuple(domain) != DOMAIN:
        return False, [DOMAIN_NOT_PERFUSION]
    for name, value in (("case_id", case_id), ("environment", environment), ("family", family),
                        ("lineage", lineage)):
        if value is None or (isinstance(value, str) and not value.strip()):
            return False, [f"{RUN_DIMENSION_NOT_NAMED}: {name}"]
    reasons: list = []
    grant = LIVE_GRANT
    if LIVE_GRANT_ID in SUPERSEDED:                 # no puede pasar por construcción, y se comprueba igual
        return False, [f"{SUPERSEDED_FOR_NEW_SESSIONS}: {LIVE_GRANT_ID}"]
    found = grant_problems(grant, case_id=case_id, environment=environment, family=family, domain=domain,
                           snapshot_id=snapshot_id, lineage=lineage)
    if found:
        reasons.extend(found)
    else:
        if grant.get("status") != STATUS_ACTIVE:
            reasons.append(f"{IS_NOT_ACTIVE}: {grant.get('grant_id')} lleva {grant.get('status')}")
        reasons.extend(activation_problems(assume_satisfied))
    return (not reasons), reasons


def summary(grant: Mapping | None = None) -> dict:
    """Lo que un artefacto diría de la concesión: identidad y ligaduras, nunca el cuerpo entero."""
    grant = LIVE_GRANT if grant is None else grant
    gate = dict(grant.get("mental_status_gate") or {})
    return {"grant_id": grant.get("grant_id"), "grant_version": grant.get("grant_version"),
            "kind": grant.get("kind"), "status": grant.get("status"), "authority_mode": grant.get("authority_mode"),
            "fingerprint": grant.get("fingerprint"), "domain": list(grant.get("domain") or ()),
            "derived_labels": list(dict(grant.get("observable") or {}).get("derived_labels") or ()),
            "excluded_domains": list(grant.get("excluded_domains") or ()),
            "cases": list(grant.get("cases") or ()), "family": grant.get("family"),
            "perfusion_snapshot_id": dict(grant.get("perfusion_snapshot") or {}).get("id"),
            "core_version": dict(grant.get("core_lineage") or {}).get("version_id"),
            "mental_status_gate": {"site": gate.get("site"), "isolation": gate.get("isolation"),
                                   "authority_over_consciousness": gate.get("authority_over_consciousness"),
                                   "physiological_relation": gate.get("physiological_relation")},
            "activation_conditions_pending": len(activation_problems()),
            "window_max_minute": dict(grant.get("window") or {}).get("max_minute"),
            "decision_reference": grant.get("decision_reference")}


def what_this_grant_does_not_do() -> tuple:
    return ("no activa nada: su estado es `PREPARED_NOT_ACTIVE` y `permits()` devuelve `False` siempre",
            "no concede autoridad sobre la consciencia ni escribe `mental_status`",
            "no muta ni sustituye la concesión de presión ni la de norepinefrina",
            "no elige ninguna instantánea de parámetros del relleno: declara que no existe",
            "no levanta ningún congelamiento del lector ni edita `clinical_core/`",
            "no amplía `COMMON_CORE_RUNTIME_AUTHORITY`, que sigue en `False`")


def _guard_the_grant() -> None:
    """Se niega a importar una concesión que haya derivado: su cuerpo tiene que casar con la huella fijada aquí."""
    for body, pinned in ((_BODY, GRANT_FINGERPRINT), (_BODY_V2, GRANT_FINGERPRINT_V2)):
        if fingerprint_of(body) != pinned:
            raise RuntimeError(f"el cuerpo de una concesión de perfusión cambió (huella {fingerprint_of(body)}): una "
                               "concesión no se edita; emite una versión nueva y fija su huella")
    if set(SUPERSEDED) != {item["grant_id"] for item in REGISTERED_GRANTS} - {LIVE_GRANT_ID}:
        raise RuntimeError("toda versión registrada menos la vigente tiene que estar declarada superada")
    for registered in REGISTERED_GRANTS:
        found = grant_problems(registered)
        if found:
            raise RuntimeError(f"la concesión registrada {registered.get('grant_id')} no es válida: {found}")
    if not activation_problems():
        raise RuntimeError("ninguna condición de activación pendiente: este módulo no puede declarar satisfecho lo "
                           "que sólo una certificación o una decisión docente satisface")
    if LIVE_GRANT.get("status") == STATUS_ACTIVE:
        raise RuntimeError("la concesión registrada está activa: este encargo prepara la concesión y no la activa")


_guard_the_grant()
