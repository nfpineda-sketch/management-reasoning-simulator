"""Punto 6 del mandato del 2026-12-29 · LAS DEMÁS FAMILIAS: qué es alcanzable, con qué criterio, y dos precedencias.

QUÉ AUTORIZA ESTA CAPA. El punto 6 aprueba **direcciones de desarrollo** —no magnitudes— para nueve mecanismos
(potasio y calcio por membrana, excitabilidad y conducción; bradicardia separando ritmo, bloqueo estructural,
efectos farmacológicos y escape; lactato por producción y aclaramiento; insuficiencia respiratoria separando
ventilación, oxigenación, mecánica y PaCO₂; recuperación neurológica específica por causa; vasopresores por
respuestas dependientes del llenado, tono, gasto y distribución; congestión con una sola autoridad sobre cada canal;
trauma por balance hemorrágico, drenaje y control de la fuente; cólico renal infectado por desenlaces del control de
la fuente; y colapso por mecanismos específicos y concurrentes) y manda **medir y construir alternativas
comparables, no elegir**. Fija además dos órdenes de precedencia y tres prohibiciones, que esta capa respeta y
**mide** en vez de citar:

  P1  «Resuelve la entrega de llegada antes de fijar la reserva de extracción de GI.»
  P2  «Estudia la reserva vasodilatadora antes de elegir definitivamente la regla de composición cerebral.»
  X1  «No afirmes que una compensación utilizada equivale automáticamente a deterioro.»
  X2  «Cuando falte una magnitud fundamentada, utiliza análisis de sensibilidad y alternativas transparentes. No
       introduzcas precisión artificial.»
  X3  «Conserva alternativas experimentales y adopta candidatos reversibles cuando exista una justificación
       explícita.»

QUÉ NO HACE. No elige, calibra ni propone ninguna magnitud. No abre ninguna enmienda del núcleo —y donde una
dirección la exigiría, lo **dice**—. No edita `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py`, `development_trajectory.py` ni ningún registro sellado de `docs/revision/`. No toca las guardas de
aislamiento ni ensancha ninguna lista de excepciones. No amplía ninguna autoridad:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No toca la puntuación, no alcanza ninguna pantalla, no usa IA ni
red, no persiste nada y no inicia el piloto. **No resuelve la contradicción abierta de `TD-660` / `TD-680`**: pide
el punto del perfil por su constante (`runtime_shadow_families.COMMITTED`) y, cuando corre rincones, los nombra.

DÓNDE VIVE Y POR QUÉ AQUÍ. Módulos de la raíz con prefijo `test_`, como los demás arneses de análisis del proyecto
(`test_phase9_observables_analysis.py`, `test_physiology_common_mechanisms_analysis.py`). Dos consecuencias medidas
y no prometidas: el **censo de módulos raíz sigue en 370** —el censo cuenta los `*.py` de la raíz que no empiezan
por `test_`— y la **superficie de la guarda de aislamiento no cambia** —`test_shadow_core_isolation` salta todo
archivo cuyo nombre empieza por `test_`, así que esta capa no abre ningún camino del tiempo de ejecución al núcleo
y no hace falta declarar ningún paquete nuevo de sólo desarrollo—. Poner esto en un paquete habría exigido
ensanchar `DEVELOPMENT_ONLY_PACKAGES`, que el encargo prohíbe: el camino se **corta**, no se declara.

LO QUE OTRAS LÍNEAS YA MIDIERON Y ESTO NO REHACE, citado con su ruta:
  * el **lactato por producción y aclaramiento** está medido y publicado en `docs/PHASE9_LACTATE_AND_PACO2.md`
    (dos términos separados, dos parámetros propios; la separación terapéutica a 60 min es 0,0431 mmol/L);
  * «una compensación utilizada no es deterioro» tiene trabajo publicado: la vía difusiva **agrava y nunca inicia**
    y los 120 minutos de carga cerebral pasaron a 0 (`docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md`);
  * el **precedente del criterio** es `docs/PHASE5_SEVENTH_FAMILY.md`: la regla de la sexta familia reaplicada con
    seis migradas, y la conclusión de que no hay séptima. Se reusa el **método** (una regla que puede no elegir, con
    su control negativo), no la conclusión;
  * el **registro de dominios de autoridad** (`runtime_authority.AUTHORITY_DOMAINS`) y el **sitio de escritura del
    laboratorio** (`laboratory_site/`) son de hoy y se **leen**: ninguno se duplica y ninguno se edita;
  * la atropina medida en el bloqueo AV completo está en `test_case_trajectories.av_block_contrast`.
"""
from __future__ import annotations

import dataclasses
import functools
from types import MappingProxyType
from typing import Mapping, Sequence

MODULE_VERSION = "P10-OF-1"

#: El horizonte del encuentro y la hora con que se juzga una reanimación. Ninguno se elige aquí: son los que la
#: etapa 3B, el piloto y los expedientes anteriores ya usan.
ENCOUNTER_MIN = 120
RESUSCITATION_MIN = 60

#: Las tres clases de fundamento que el encargo exige separar en toda cifra que esta capa publique.
EVIDENCE = "EVIDENCIA_PUBLICADA"
INFERENCE = "INFERENCIA_DE_ESTA_CAPA"
MODELLING = "DECISION_DE_MODELADO"
EVIDENCE_CLASSES = (EVIDENCE, INFERENCE, MODELLING)

#: Lo que esta capa no hace, para que ningún registro tenga que deducirlo.
THIS_LAYER_DOES_NOT = (
    "elegir, calibrar ni proponer una magnitud",
    "abrir una enmienda del núcleo",
    "editar clinical_core/, el lector, validation/, los baselines, clinical_cases.py, las concesiones, las "
    "instantáneas, app.py ni ningún registro sellado",
    "tocar las guardas de aislamiento ni ensanchar ninguna lista de excepciones",
    "ampliar ninguna autoridad: COMMON_CORE_RUNTIME_AUTHORITY sigue en False",
    "alcanzar ninguna pantalla, persistir nada, usar IA o red, ni iniciar el piloto",
    "resolver la contradicción abierta de TD-660 / TD-680",
)


# == 0 · utilidades de lectura ====================================================================================

def _mod():
    """Los módulos que esta capa lee. Importados dentro de las funciones: la capa no se carga al importar."""
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv
    from clinical_core import integration as ig
    return rsf, dv, ig


def _declared(anchors, **changes):
    """Los mismos anchors con un parámetro de caso cambiado y su procedencia **declarada** como sonda sintética.

    El núcleo rechaza un parámetro no neutro sin fuente (`explicit_case`, `approved_family_default` o
    `synthetic_probe`). Esta capa usa siempre la tercera, que es lo que es: una sonda de medición, nunca un valor
    aprobado ni un arribo nuevo del caso.
    """
    from clinical_core.state import FrozenRecord
    source = {**dict(anchors.declared), **{name: "synthetic_probe" for name in changes}}
    return dataclasses.replace(anchors, declared=FrozenRecord(source), **changes)


def _registered_cases() -> tuple:
    """Los casos de los adaptadores **registrados**, en el orden en que el registro los declara."""
    rsf, _, _ = _mod()
    return tuple((family, case) for family, adapter in rsf.ADAPTERS.items() for case in adapter.cases)


def _run(family: str, case: str, horizon: int, *, anchors=None, profile=None):
    """`(anchors, profile, states)` de una corrida del adaptador registrado. El punto se pide por su constante."""
    rsf, _, ig = _mod()
    adapter = rsf.ADAPTERS[family]
    a = adapter.anchors(case, rsf.COMMITTED) if anchors is None else anchors
    p = adapter.profile(rsf.COMMITTED) if profile is None else profile
    return a, p, ig.run(a, adapter.writers(case, rsf.COMMITTED), horizon, p).states


def _bank_cases(family: str) -> tuple:
    """Los casos del banco de una familia, con su identificador. Lectura: no se copia ninguna cifra del caso."""
    import clinical_cases as cc
    return tuple(variant for variant in cc.FAMILIES.get(family, {}).get("variants", ()))


def _at(mapping, path: Sequence[str]):
    """El valor de un caso en una ruta anidada, o `None`. Nunca inventa un valor por omisión."""
    node = mapping
    for key in path:
        if not isinstance(node, Mapping) or key not in node:
            return None
        node = node[key]
    return node


# == A · EL CENSO: las diez direcciones por seis compuertas =======================================================
#
# LA REGLA, dicha antes de aplicarla, porque un criterio que se explica después del resultado no es un criterio.
#
# El encargo manda ordenar por **vía común compartida** y no por coste, y da la razón medida: ordenar por coste puso
# primero la hemoglobina y el lactato, los dos más baratos del censo, y se estrellaron porque no tenían dónde
# aterrizar (`docs/PHASE10_LEGACY_RETIREMENT_PLAN.md` §3). De modo que la regla es una **conjunción** de cuatro
# compuertas en orden de dependencia, más dos descuentos:
#
#   G1  DESTINO      ¿existe en el núcleo el mecanismo que recibiría la dirección? Un nombre que el núcleo no
#                    declare no es un destino, y una dirección sin destino exige una Enmienda: se DICE y no se abre.
#   G2  COMPARTIDA   ¿la vía es común a más de una familia, o es un motor de enfermedad? El mandato prohíbe motores
#                    por enfermedad, así que una vía de una sola familia no es una vía común.
#   G3  ENTRADA      ¿algún caso del banco declara lo que la dirección necesita leer? Es la lección de
#                    `preload_congestion` y del colapso: un acoplamiento sin entrada no es una familia.
#   G4  ATERRIZAJE   ¿el valor tiene dónde escribirse? Es la lección de `TD-670` y del sitio del laboratorio.
#   D1  YA HECHO     una dirección con módulo candidato publicado no se rehace: se cita.
#   D2  PRECEDENCIA  una dirección que el mandato pone detrás de otra no se adelanta.
#
# Una dirección es ALCANZABLE si pasa G1..G4. Entre las alcanzables, se elige la que más vía común comparte **y**
# cuya entrada el banco declara entera; el empate se rompe por la que no exige una Enmienda nueva.
#
# El control negativo de la regla es el mismo que el de la séptima familia: una regla que nunca elige no se
# distingue de una regla que mide. Aquí se comprueba en los dos sentidos —con las compuertas relajadas la regla
# elige otra cosa, y un nombre de mecanismo que el núcleo no declare se DICE en vez de arrastrarse—.

REACHABLE = "ALCANZABLE"
NO_DESTINATION = "SIN_DESTINO_EN_EL_NUCLEO"
NOT_SHARED = "NO_ES_UNA_VIA_COMUN"
NO_ENTRY = "SIN_ENTRADA_EN_EL_BANCO"
NO_LANDING = "SIN_DONDE_ATERRIZAR"

#: Las diez direcciones del punto 6, con lo que cada una necesitaría. Ninguna fila contiene una magnitud.
#:
#: `core_symbols`  nombres del núcleo que la dirección recibiría. Se comprueban por introspección: un nombre que el
#:                 núcleo ya no declare se dice, no se arrastra.
#: `couplings`     acoplamientos comunes declarados que la dirección alimentaría, entre los que el propio núcleo
#:                 declara (`test_mechanism_matrix_analysis.declared_mechanisms`).
#: `families`      familias del banco de las que la dirección habla.
#: `entry_paths`   dónde el caso declararía lo que la dirección lee, como ruta dentro del caso del banco.
#: `landing`       el campo observable o de laboratorio que la dirección escribiría.
#: `built`         el módulo candidato ya publicado, si lo hay.
DIRECTIONS: Mapping[str, Mapping] = MappingProxyType({
    "potasio_calcio_membrana": MappingProxyType({
        "what": "potasio y calcio por mecanismos de membrana, excitabilidad y conducción",
        "core_symbols": ("clinical_core.conduction.DECLARED_BLOCK_GOVERNS",
                         "clinical_core.state.Channel.K"),
        "couplings": (),
        "families": ("bradycardia",),
        "entry_paths": (("case", ("engine", "bradycardia", "potassium"), "el potasio que el caso declara"),),
        "landing": ("hr", "rhythm", "qrs_ms"),
        "built": "phase6_mechanisms.membrane_excitability",
    }),
    "bradicardia_ritmo_bloqueo_farmaco_escape": MappingProxyType({
        "what": "bradicardia separando ritmo, bloqueo estructural, efectos farmacológicos y escape",
        "core_symbols": ("clinical_core.conduction.DECLARED_BLOCK_GOVERNS",
                         "clinical_core.collapse_architecture.AVB",
                         "clinical_core.chronotropic_reserve.reserve_bpm"),
        "couplings": (),
        "families": ("bradycardia", "acs"),
        "entry_paths": (("case", ("engine", "bradycardia", "cause"), "la causa que el caso declara"),
                        ("case", ("engine", "bradycardia", "block"), "el bloqueo estructural declarado"),
                        ("case", ("engine", "bradycardia", "escape_rate"), "la frecuencia de escape del propio paciente"),
                        ("case", ("engine", "coronary", "territory"), "el territorio que decide dónde se sienta el bloqueo")),
        "landing": ("hr", "rhythm"),
        "built": "phase6_mechanisms.bradycardia",
    }),
    "lactato_produccion_aclaramiento": MappingProxyType({
        "what": "lactato por producción y aclaramiento diferenciados, sin identificarlo con una deuda de oxígeno",
        "core_symbols": ("clinical_core.derived.lactate_after_minute",),
        "couplings": ("lactate_kinetics",),
        "families": ("gi_bleed", "acs"),
        "entry_paths": (("case", ("engine", "baseline_lactate"), "el lactato basal del caso"),
                        ("anchor", "arrival_lactate_excess", "la fracción de lactato de llegada que puede aclararse")),
        "landing": ("lactate_mmol_l",),
        "built": "phase6_mechanisms.lactate",
    }),
    "insuficiencia_respiratoria_cuatro": MappingProxyType({
        "what": "insuficiencia respiratoria separando ventilación, oxigenación, mecánica y PaCO₂",
        "core_symbols": ("clinical_core.derived.respiration",),
        "couplings": ("respiratory_mechanics", "respiratory_distress", "acid_base"),
        "families": ("asthma", "opioid", "pneumonia", "pulmonary_edema", "pulmonary_embolism"),
        "entry_paths": (("case", ("observable", "work_of_breathing"), "el trabajo respiratorio de llegada"),
                        ("anchor", "arrival_mechanics_efficiency", "la eficiencia mecánica de llegada"),
                        ("anchor", "arrival_paco2", "la PaCO₂ de llegada que el caso declara")),
        "landing": ("paco2_mm_hg", "ph"),
        "built": None,
    }),
    "recuperacion_neurologica_por_causa": MappingProxyType({
        "what": "recuperación neurológica específica por causa",
        "core_symbols": ("clinical_core.systemic_consciousness.ARRIVAL_FLOOR",),
        "couplings": ("central_availability",),
        "families": ("opioid", "hypoglycemia", "gi_bleed"),
        "entry_paths": (("case", ("observable", "mental_status"), "el estado mental de llegada"),
                        ("anchor", "consciousness_level", "el nivel de consciencia de llegada del núcleo")),
        "landing": ("mental_status",),
        "built": "phase6_mechanisms.consciousness_recovery",
    }),
    "vasopresores_llenado_tono_gasto_distribucion": MappingProxyType({
        "what": "vasopresores por respuestas dependientes del llenado, tono, gasto y distribución",
        "core_symbols": ("clinical_core.integration.VASCULAR_TONE",
                         "clinical_core.derived.VASODILATORY_BURDEN"),
        "couplings": ("vascular_tone", "vasodilatory_burden"),
        "families": ("gi_bleed", "anaphylaxis", "pulmonary_edema", "pulmonary_embolism"),
        "entry_paths": (("anchor", "preload_fraction", "el llenado de llegada, del que depende la respuesta"),
                        ("anchor", "arrival_vasodilatory_burden", "el tono perdido de llegada")),
        "landing": ("sbp", "dbp"),
        "built": None,
    }),
    "congestion_una_autoridad_por_canal": MappingProxyType({
        "what": "congestión con una sola autoridad sobre cada canal y composición explícita",
        "core_symbols": ("clinical_core.derived.PRELOAD_CONGESTION",
                         "clinical_core.derived.LUNG_WATER_CLEARANCE"),
        "couplings": ("preload_congestion", "lung_water_clearance", "lung_water_gas_exchange"),
        "families": ("pulmonary_edema", "acs"),
        "entry_paths": (("anchor", "pump_reserve", "una reserva de bomba reducida, sin la que no hay congestión por precarga"),),
        "landing": ("spo2", "work_of_breathing"),
        "built": None,
    }),
    "trauma_balance_drenaje_control": MappingProxyType({
        "what": "trauma por balance hemorrágico, drenaje y control de la fuente diferenciados",
        "core_symbols": ("clinical_core.derived.BLOOD_COMPOSITION",),
        "couplings": ("blood_composition",),
        "families": ("trauma",),
        "entry_paths": (("case", ("engine", "trauma", "sources"), "las fuentes de sangrado que el caso declara"),),
        "landing": ("sbp", "hemoglobin_g_dl"),
        "built": "phase6_mechanisms.thoracic_haemorrhage",
    }),
    "colico_renal_infectado_control_fuente": MappingProxyType({
        "what": "cólico renal infectado por desenlaces del control de la fuente y evolución temporal",
        "core_symbols": ("clinical_core.derived.SYSTEMIC_STRESS",),
        "couplings": ("systemic_stress",),
        "families": ("renal_colic",),
        "entry_paths": (("case", ("engine", "renal", "infected"), "la obstrucción infectada que el caso declara"),),
        "landing": ("sbp", "temperature_c"),
        "built": "phase6_mechanisms.obstructed_source",
    }),
    "colapso_especifico_y_concurrente": MappingProxyType({
        "what": "colapso por mecanismos específicos y concurrentes, sin umbrales universales sin respaldo",
        "core_symbols": ("clinical_core.derived.COLLAPSE",),
        "couplings": ("collapse",),
        "families": ("gi_bleed", "acs", "pulmonary_embolism"),
        "entry_paths": (("profile", "collapse_output_threshold", "el umbral de gasto que un perfil tendría que declarar"),
                        ("profile", "collapse_burden_limit", "el límite de carga, que el núcleo exige junto al umbral")),
        "landing": ("pulse_present",),
        "built": "phase6_mechanisms.collapse",
    }),
})

#: Lo que el mandato pone delante de qué. No es una preferencia de esta capa: son sus dos frases, citadas.
PRECEDENCE: Mapping[str, str] = MappingProxyType({
    "entrega_de_llegada_antes_que_la_reserva_de_extraccion_de_GI":
        "«Resuelve la entrega de llegada antes de fijar la reserva de extracción de GI.»",
    "reserva_vasodilatadora_antes_que_la_regla_de_composicion_cerebral":
        "«Estudia la reserva vasodilatadora antes de elegir definitivamente la regla de composición cerebral.»",
})


def _resolves(dotted: str) -> bool:
    """¿El núcleo declara todavía este nombre? Por introspección, no por una lista."""
    import importlib
    parts = dotted.split(".")
    for cut in range(len(parts), 1, -1):
        try:
            node = importlib.import_module(".".join(parts[:cut]))
        except ImportError:
            continue
        try:
            for name in parts[cut:]:
                node = getattr(node, name)
        except AttributeError:
            return False
        return True
    return False


def _module_exists(dotted: str | None) -> bool:
    import pathlib
    if not dotted:
        return False
    return (pathlib.Path(__file__).resolve().parent / pathlib.Path(*dotted.split("."))).with_suffix(".py").exists()


def _neutral_of(obj, field: str):
    """El valor NEUTRO de un campo: el que el núcleo declara como tal, y si no, el propio por omisión del dataclass.

    Hace falta porque no todo campo de los anchors está en `CASE_PARAMETERS` —`arrival_vasodilatory_burden`,
    `arrival_mechanics_efficiency`, `arrival_paco2` y `consciousness_level` no lo están— y tomar «no está en la
    tabla» por «no declarado» daría un cero por el motivo equivocado, que es peor que no medir.
    """
    from clinical_core.state import CASE_PARAMETERS
    if field in CASE_PARAMETERS:
        return CASE_PARAMETERS[field], "CASE_PARAMETERS"
    for item in dataclasses.fields(obj):
        if item.name == field:
            if item.default is not dataclasses.MISSING:
                return item.default, "el valor por omisión del propio campo"
            if item.default_factory is not dataclasses.MISSING:       # type: ignore[misc]
                return item.default_factory(), "el valor por omisión del propio campo"   # type: ignore[misc]
    return None, "sin neutro declarado"


@functools.lru_cache(maxsize=128)
def _declares(family: str, kind: str, field: str) -> tuple:
    """Los casos de una familia cuyo adaptador registrado declara ese campo con un valor NO neutro.

    `kind` dice dónde vive el campo: `anchor` en los anchors del adaptador (donde el propio núcleo guarda la
    procedencia, `anchors.declared`), `profile` en su perfil. Un caso que no se puede anclar
    (`ArrivalNotAnchorable`) se cuenta como no declarado y se **dice**: no se le inventa un arribo.
    """
    rsf, _, _ = _mod()
    adapter = rsf.REGISTERED_ADAPTERS.get(family)
    if adapter is None:
        return ()
    found, refused = [], []
    for case in getattr(adapter, "cases", ()):
        try:
            anchors = adapter.anchors(case, rsf.COMMITTED)
            carrier = anchors if kind == "anchor" else adapter.profile(rsf.COMMITTED)
        except Exception as error:
            refused.append((case, type(error).__name__))
            continue
        if kind == "anchor" and field in dict(anchors.declared):
            found.append(case)
            continue
        if not hasattr(carrier, field):
            continue
        neutral, _ = _neutral_of(carrier, field)
        value = getattr(carrier, field)
        if value is not None and value != neutral:
            found.append(case)
    _declares.refused = tuple(refused)          # type: ignore[attr-defined]
    return tuple(found)


@functools.lru_cache(maxsize=4)
def direction_census(relaxed: tuple = ()) -> dict:
    """Las diez direcciones por las cuatro compuertas y los dos descuentos, medidas sobre el núcleo y el banco.

    `relaxed` existe **sólo** para el control negativo de la regla: nombrar una compuerta la da por cumplida, y una
    prueba comprueba que entonces la regla elige otra cosa. Vacío en toda lectura real.
    """
    import clinical_cases as cc
    import laboratory_site
    import test_mechanism_matrix_analysis as mm
    rsf, _, _ = _mod()
    declared_couplings = set(mm.declared_mechanisms()["coupling"])
    lab_fields = set(laboratory_site.FIELDS)
    registered = set(rsf.REGISTERED_ADAPTERS)

    rows, unknown_names, unknown_couplings = {}, {}, {}
    for name, row in DIRECTIONS.items():
        missing = tuple(sym for sym in row["core_symbols"] if not _resolves(sym))
        if missing:
            unknown_names[name] = missing
        strangers = tuple(c for c in row["couplings"] if c not in declared_couplings)
        if strangers:
            unknown_couplings[name] = strangers

        # G2: una vía común es la que más de una familia alimentaría, y que el núcleo declare el acoplamiento.
        families = tuple(row["families"])
        with_adapter = tuple(f for f in families if f in registered)

        # G3: cuántos casos declaran lo que la dirección lee. Dos clases de entrada, y ninguna se mezcla:
        #   "case"    una ruta dentro del caso del banco, leída tal como el banco la escribe;
        #   "anchor"  un parámetro de caso leído de los anchors del adaptador REGISTRADO, que es donde el propio
        #             núcleo guarda la procedencia. Un parámetro en su valor neutro NO cuenta como declarado: la
        #             omisión neutra no es una declaración (es la regla que el propio núcleo aplica en
        #             `Anchors.__post_init__`, y la que `phase6_mechanisms.membrane_excitability` llama
        #             K_UNKNOWN: «un dato desconocido no es un dato normal»).
        entry = {}
        for kind, locator, what in row["entry_paths"]:
            if kind == "case":
                found = tuple(variant["id"] for family in families for variant in _bank_cases(family)
                              if _at(variant, tuple(locator)) is not None)
                where = "banco: " + "/".join(locator)
            else:
                found = tuple(case for family in families for case in _declares(family, kind, str(locator)))
                where = f"{'anchors' if kind == 'anchor' else 'perfil'} del adaptador registrado: {locator}"
            entry[where] = {"what": what, "kind": kind, "cases": found, "count": len(found)}
        bank_cases = sum(len(_bank_cases(f)) for f in families)
        # G3b: y JUNTAS, en el mismo paciente. Una dirección que pide separar N cosas necesita un paciente que las
        # declare a la vez; si cada una la declara un paciente distinto, la separación no tiene en quién observarse.
        # Es la misma lección que `docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md` §1.2 llamó «coincidencia por vacío»:
        # contar como cumplida una comprobación que no tiene nada que leer.
        every_case = tuple(sorted({case for item in entry.values() for case in item["cases"]}))
        together = {case: sum(1 for item in entry.values() if case in item["cases"]) for case in every_case}
        best = max(together.values(), default=0)
        entry_together = {"routes": len(entry), "best_case_declares": best,
                          "cases_that_declare_the_most": tuple(c for c, n in together.items() if n == best and n),
                          "all_routes_in_one_patient": bool(entry) and best == len(entry)}

        # G4: dónde aterrizaría. El único mecanismo de escritura escribe `state["observable"]`; el laboratorio
        # tiene desde hoy su región paralela, y lo que no está en ninguno de los dos no tiene destino.
        landing = {}
        for field in row["landing"]:
            in_observable = tuple(variant["id"] for family in families for variant in _bank_cases(family)
                                  if field in (variant.get("observable") or {}))
            landing[field] = {"in_the_observable_of": len(in_observable),
                              "in_the_laboratory_write_site": field in lab_fields}
        has_landing = any(v["in_the_observable_of"] or v["in_the_laboratory_write_site"] for v in landing.values())

        gates = {
            "G1_destino": (not missing) or "G1" in relaxed,
            "G2_compartida": (len(families) > 1 and len(with_adapter) > 0) or "G2" in relaxed,
            "G3_entrada": any(item["count"] for item in entry.values()) or "G3" in relaxed,
            "G4_aterrizaje": has_landing or "G4" in relaxed,
        }
        why = (NO_DESTINATION if not gates["G1_destino"] else NOT_SHARED if not gates["G2_compartida"]
               else NO_ENTRY if not gates["G3_entrada"] else NO_LANDING if not gates["G4_aterrizaje"] else REACHABLE)
        rows[name] = {
            "what": row["what"], "gates": gates, "verdict": why,
            "families": families, "families_with_a_registered_adapter": with_adapter,
            "bank_cases_of_those_families": bank_cases, "entry_together": entry_together,
            "couplings": tuple(row["couplings"]), "entry": entry, "landing": landing,
            "core_symbols_the_core_no_longer_declares": missing,
            "couplings_the_core_no_longer_declares": strangers,
            "already_built": row["built"], "built_module_exists": _module_exists(row["built"]),
        }
    return {"module_version": MODULE_VERSION, "relaxed_gates": tuple(relaxed), "directions": rows,
            "reachable": tuple(sorted(n for n, r in rows.items() if r["verdict"] == REACHABLE)),
            "names_the_core_no_longer_declares": unknown_names,
            "couplings_the_core_no_longer_declares": unknown_couplings,
            "declared_couplings_of_the_core": len(declared_couplings),
            "registered_adapters": len(registered),
            "families_without_an_adapter": tuple(sorted(set(cc.FAMILIES) - registered))}


def the_choice(relaxed: tuple = ()) -> dict:
    """La dirección elegida por la regla, con la cifra que la elige y el descarte de cada una de las demás.

    La regla puede **no elegir**: si ninguna dirección pasa las cuatro compuertas, eso es el resultado, igual que
    «no hay séptima familia» lo fue en su día. Lo que la regla nunca hace es elegir sin decir con qué cifra.
    """
    census = direction_census(tuple(relaxed))
    rows = census["directions"]
    reachable = [name for name in census["reachable"]]
    def key(name):
        row = rows[name]
        juntas = row["entry_together"]
        return (juntas["best_case_declares"], len(row["families_with_a_registered_adapter"]),
                sum(1 for item in row["entry"].values() if item["count"]), name)
    ordered = sorted(reachable, key=key, reverse=True)
    chosen = ordered[0] if ordered else None
    because = None
    if chosen:
        juntas = rows[chosen]["entry_together"]
        because = (f"de las {len(ordered)} alcanzables, es la que más piezas de su entrada declara EN UN MISMO "
                   f"paciente: {juntas['best_case_declares']} de {juntas['routes']} rutas, en "
                   f"{list(juntas['cases_that_declare_the_most'])}. Las demás alcanzables llegan a "
                   + ", ".join(f"{name} {rows[name]['entry_together']['best_case_declares']}/"
                               f"{rows[name]['entry_together']['routes']}" for name in ordered[1:]))
    return {"relaxed_gates": tuple(relaxed), "reachable": tuple(ordered), "chosen": chosen,
            "chosen_because": because,
            "rejected": {name: rows[name]["verdict"] for name in rows if rows[name]["verdict"] != REACHABLE}}


# == B · PRECEDENCIA 1 · la entrega de llegada antes que la reserva de extracción de GI ============================
#
# POR QUÉ EL ORDEN ES ÉSE, Y POR QUÉ ES UNA MEDICIÓN Y NO UNA PREFERENCIA. El déficit que el núcleo integra es
# `effective_oxygen_deficit(demanda, entrega, reserva) = max(0, demanda − reserva × entrega)`, y la entrega es
# `arrival_delivery_ratio × delivery_rel`. De modo que lo único que llega al déficit —y por él a la deuda, al
# lactato y a todo lo que cuelga de ellos— es el **producto** `reserva × entrega de llegada`. El propio núcleo lo
# declara en dos sitios y no hace falta deducirlo: `derived.py` («Only reserve x arrival_delivery_ratio reaches D»)
# y `blood_anchors.COMBINATIONS["reserve"]` («alone it moves only the ADEQUATE / COMPENSATED label»), que clasifica
# la reserva como `NON_IDENTIFIABLE_SEPARATELY`. Esta capa lo **mide sobre pacientes** en vez de citarlo, porque una
# declaración del núcleo sobre sí mismo también puede quedar obsoleta.

SUPPLY_PRODUCT = "reserva_de_extraccion x entrega_de_llegada"


@functools.lru_cache(maxsize=8)
def supply_product_degeneracy(case: str = "gi_bleed_57m", horizon: int = RESUSCITATION_MIN) -> dict:
    """Con el producto FIJO, mover la reserva de extracción no mueve ningún número: sólo mueve la etiqueta.

    Control negativo y control positivo, los dos sobre el mismo paciente:
      * negativo — con `reserva × entrega` constante, el déficit, la deuda y la PAM son idénticos en todos los
        minutos para reservas 1,0 · 2,0 · 2,5 · 3,0, y lo único que cambia es el nombre del estado de oxígeno;
      * positivo — cambiando el producto, los números SÍ se mueven. Sin él, «idéntico» no distinguiría una
        degeneración estructural de una sonda que no hace nada.
    """
    _, dv, _ = _mod()
    rsf, _, _ = _mod()
    adapter = rsf.ADAPTERS["gi_bleed"]
    base_anchors = adapter.anchors(case, rsf.COMMITTED)
    base_profile = adapter.profile(rsf.COMMITTED)
    ratio0 = float(base_anchors.arrival_delivery_ratio)
    reserve0 = float(base_profile.oxygen_extraction_reserve)
    product = ratio0 * reserve0

    def series(ratio: float, reserve: float) -> list:
        anchors = _declared(base_anchors, arrival_delivery_ratio=ratio)
        profile = dataclasses.replace(base_profile, oxygen_extraction_reserve=reserve)
        _, _, states = _run("gi_bleed", case, horizon, anchors=anchors, profile=profile)
        rows = []
        for state in states:
            reading = dv.derive(state, anchors, profile)
            balance = dv.oxygen_balance(dv.effective_delivery(reading.delivery_rel, anchors),
                                        state.aux.oxygen_demand, profile.oxygen_extraction_reserve)
            rows.append({"deficit": round(float(balance.effective_deficit), 12),
                         "debt": round(float(state.D), 12), "map": round(float(reading.map), 9),
                         "label": balance.state})
        return rows

    reference = series(ratio0, reserve0)
    same_product, other_product = {}, {}
    for reserve in (1.0, 2.0, 2.5, 3.0):
        rows = series(product / reserve, reserve)
        same_product[reserve] = {
            "arrival_delivery_ratio": round(product / reserve, 9),
            "deficit_identical": all(abs(a["deficit"] - b["deficit"]) < 1e-12 for a, b in zip(reference, rows)),
            "debt_identical": all(abs(a["debt"] - b["debt"]) < 1e-12 for a, b in zip(reference, rows)),
            "map_identical": all(abs(a["map"] - b["map"]) < 1e-9 for a, b in zip(reference, rows)),
            "labels": tuple(sorted({row["label"] for row in rows})),
            "minutes_relabelled": sum(1 for a, b in zip(reference, rows) if a["label"] != b["label"]),
        }
    # El control positivo: la MISMA reserva, con el producto movido. Un solo cambio, para que muerda solo.
    for reserve in (2.0, 2.5):
        rows = series(ratio0, reserve)
        other_product[reserve] = {
            "arrival_delivery_ratio": ratio0, "product": round(ratio0 * reserve, 9),
            "deficit_identical": all(abs(a["deficit"] - b["deficit"]) < 1e-12 for a, b in zip(reference, rows)),
            "last_deficit": rows[-1]["deficit"], "reference_last_deficit": reference[-1]["deficit"],
        }
    return {
        "case": case, "minutes": horizon, "quantity": SUPPLY_PRODUCT,
        "registered_arrival_delivery_ratio": ratio0, "registered_extraction_reserve": reserve0,
        "product": product, "evidence_class": EVIDENCE,
        "with_the_product_held": same_product, "with_the_product_moved": other_product,
        "what_the_core_says_of_itself": {
            "derived": "Only reserve x arrival_delivery_ratio reaches D",
            "blood_anchors": "alone it moves only the ADEQUATE / COMPENSATED label",
        },
        "says": ("con el producto fijo, elegir la reserva de extracción de GI no elige ninguna fisiología: elige "
                 "cómo se LLAMA el minuto. Por eso la entrega de llegada va primero"),
    }


@functools.lru_cache(maxsize=1)
def the_two_parameterisations() -> dict:
    """Las dos parametrizaciones «discrepantes» de la entrega de llegada son el MISMO producto, medido.

    `test_core_cerebral_resolution` registró que el mismo caso tiene dos parametrizaciones declaradas del basal que
    «difieren por un factor 2,5» (0,85 en el candidato integrado de GI, 0,34 en el montaje del núcleo). Medido: 0,34
    es 0,85 dividido por la reserva 2,5 que ese montaje declara, porque la banda se escribe **como razón / reserva**
    («as every GI package does», `clinical_core/acs_reference.py`). No son dos valores en conflicto: son el mismo
    punto escrito en las dos mitades de un producto que no se puede separar.
    """
    from clinical_core import acs_reference, blood_anchors
    band = acs_reference.bands()["arrival_delivery_ratio"]
    reserve = float(acs_reference.RESERVE)
    midpoint_over_reserve = float(band.midpoint)
    return {
        "reserve_the_montage_declares": reserve,
        "band_as_the_montage_writes_it": {"lower": float(band.lower), "midpoint": midpoint_over_reserve,
                                          "upper": float(band.upper), "classification": str(band.classification)},
        "band_midpoint_times_the_reserve": round(midpoint_over_reserve * reserve, 10),
        "they_are_the_same_product": abs(midpoint_over_reserve * reserve - 0.85) < 1e-12,
        "the_band_is_written_as_ratio_over_reserve": "as every GI package does" in str(band.rule),
        "the_cores_own_classification_of_the_reserve": blood_anchors.COMBINATIONS["reserve"],
        "evidence_class": EVIDENCE,
        "says": ("la «discrepancia por un factor 2,5» entre 0,85 y 0,34 es exactamente la reserva 2,5: las dos "
                 "parametrizaciones nombran el mismo producto y no se contradicen"),
    }


#: Las tres alternativas transparentes para la reserva de extracción de GI, con la entrega de llegada que cada una
#: OBLIGA si el producto se conserva. **Ninguna elegida**, y por eso van las tres con su clase de fundamento. La
#: prohibición X2 del encargo es la razón de que esto sea una tabla y no un número.
RESERVE_ALTERNATIVES: Mapping[float, Mapping[str, str]] = MappingProxyType({
    1.0: MappingProxyType({
        "what": "la omisión neutra: no hay capacidad compensatoria modelada y cualquier entrega por debajo de la "
                "demanda es déficit",
        "basis": MODELLING,
        "the_core_says": "1 is the pre-P2I-2P model kept as the neutral default ..., not a physiological value",
        "consequence": "no existe el estado COMPENSADO: un paciente que compensa se lee como adecuado o como crítico",
    }),
    2.5: MappingProxyType({
        "what": "la que declaran las otras CINCO familias migradas (P2I-2P) y la referencia de ACS",
        "basis": INFERENCE,
        "the_core_says": "the value above 1 is TBD",
        "consequence": "la hemorragia digestiva dejaría de ser la excepción del banco en este parámetro",
    }),
    3.0: MappingProxyType({
        "what": "el extremo superior que la propia sonda de identificabilidad del núcleo explora",
        "basis": MODELLING,
        "the_core_says": "EXPLORATION['reserve'] = (1.0, 2.5, 3.0)",
        "consequence": "la entrega de llegada que obliga baja a un tercio, y con ella el margen del arribo",
    }),
})


@functools.lru_cache(maxsize=4)
def reserve_alternatives(case: str = "gi_bleed_57m") -> dict:
    """Las tres alternativas con la entrega de llegada que cada una obliga, y qué cambia de verdad en el paciente.

    Es el análisis de sensibilidad que X2 pide: no se propone una reserva, se dice qué entrega de llegada exigiría
    cada una para dejar la fisiología donde está, y qué queda sin decidir después de elegirla.
    """
    degeneracy = supply_product_degeneracy(case)
    product = degeneracy["product"]
    rows = {}
    for reserve, row in RESERVE_ALTERNATIVES.items():
        measured = degeneracy["with_the_product_held"].get(reserve, {})
        rows[reserve] = {
            **{k: row[k] for k in ("what", "basis", "the_core_says", "consequence")},
            "arrival_delivery_ratio_it_forces": round(product / reserve, 9),
            "numbers_it_moves": "ninguno" if measured.get("deficit_identical") else "el déficit",
            "minutes_it_relabels": measured.get("minutes_relabelled"),
            "labels": measured.get("labels"),
        }
    return {"case": case, "product_held": product, "alternatives": rows,
            "what_is_still_undecided_after_choosing_one": (
                "la entrega de llegada misma: el producto fija una mitad en función de la otra, no las dos"),
            "which_half_has_case_evidence": (
                "la entrega de llegada: su banda sale de observables que el caso escribe (extremidades frías, "
                "relleno 3 s, perfusión levemente alterada, lactato 3,1). La reserva de extracción no tiene banda "
                "del caso y el núcleo la declara PROVISIONAL con «the value above 1 is TBD»"),
            "evidence_class": INFERENCE}


@functools.lru_cache(maxsize=1)
def what_the_registered_adapter_declares() -> dict:
    """Y la mitad que el encargo manda resolver primero, hoy, en el adaptador que de verdad corre: **sin declarar**.

    La precedencia no es académica. Medido sobre el adaptador registrado de la hemorragia digestiva, los dos casos
    corren con la entrega de llegada en su valor NEUTRO —que el núcleo lee como «arrival delivery read as
    adequate»— y con `declared` vacío: la cantidad que el mandato manda resolver primero no está declarada por el
    caso en el sitio donde se ejecuta, y sólo existe declarada en la configuración de estudio y en la referencia de
    ACS, las dos escritas como razón / reserva.
    """
    rsf, _, _ = _mod()
    adapter = rsf.ADAPTERS["gi_bleed"]
    rows = {}
    for case in adapter.cases:
        anchors = adapter.anchors(case, rsf.COMMITTED)
        rows[case] = {"arrival_delivery_ratio": float(anchors.arrival_delivery_ratio),
                      "declared": tuple(sorted(dict(anchors.declared))),
                      "extraction_reserve": float(adapter.profile(rsf.COMMITTED).oxygen_extraction_reserve)}
    return {"cases": rows, "evidence_class": EVIDENCE,
            "says": ("los dos casos corren con la entrega de llegada neutra y sin declararla: la primera mitad de "
                     "la precedencia está sin resolver en el sitio que se ejecuta, no sólo en el estudio")}
