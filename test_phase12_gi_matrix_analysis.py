"""FD-P12-01: la **matriz efectiva** de los 17 campos del laboratorio y los nueve dominios de GI, medida.

*[Mandato del 2026-12-30, primera prioridad: «Construye la matriz efectiva de los 17 campos del laboratorio y los
nueve dominios fisiológicos de GI. Para cada uno, documenta y verifica: **quién lo calcula, quién tiene autoridad
para escribirlo, quién lo lee, qué mecanismos lo modifican, qué órdenes llegan al mecanismo, qué ve el usuario, qué
queda registrado, qué dependencias heredadas persisten.** No contabilices como integración efectiva un observable
que el núcleo calcula pero que la aplicación no lee. No sustituyas silenciosamente sus valores por resultados del
motor heredado. Si un mecanismo todavía no existe, identifica explícitamente la limitación y permite continuar el
desarrollo de los demás.»]*

QUÉ ES ESTA CAPA. **Medición, no fisiología y no migración.** Cada celda sale de una lectura del código o de una
corrida, y lleva su procedencia dentro. Ninguna celda se copia de un documento.

QUÉ REUTILIZA, SIN REHACERLO.

* los **17 campos** y sus cuatro clases de procedencia de `candidate_lab.bedside` (el laboratorio es el entorno de
  integración, no uno nuevo);
* los **nueve dominios** declarados y comprobados en `test_gi_domain_sequence_analysis.DOMAINS`;
* la **máquina de censo** de `test_integration_cost_analysis.reader_sites()`, con el campo cambiado y con el dominio
  de presión recorrido de nuevo como control de fidelidad;
* el **adaptador registrado** de la familia y la **primitiva única de ejecución** del núcleo;
* la **tabla de comparación certificada** `clinical_core.comparison.VARIABLES`, leída y no reconstruida.

QUÉ AÑADE, que ninguna capa anterior tenía.

1. Las **ocho columnas del mandato** por fila, que no son los ocho pasos del itinerario de la Fase 9: aquéllos
   preguntaban «¿hasta dónde llegó este dominio?»; éstas preguntan «¿quién lo calcula, quién lo escribe, quién lo
   lee?». Las dos mediciones son distintas y ninguna sustituye a la otra.
2. La lista medida de **lo que el núcleo calcula y la aplicación no lee**, que es lo que el mandato prohíbe contar
   como integración efectiva.
3. El **vigía de sustitución**: por campo, si la aplicación enseña el número del motor heredado bajo el nombre
   clínico de una cantidad que el núcleo SÍ calcula, y si algo de lo que se ve o de lo que queda registrado dice de
   qué motor viene.

QUÉ NO HACE. No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no elige ni calibra ningún parámetro, no escribe fisiología, no
cambia ninguna pantalla, no escribe en ningún almacén, no llama a ninguna IA, no toca la red y no inicia el piloto.
No edita `clinical_core/`, el lector, `family_engine.py`, `active_order_context.py`, `clinical_cases.py`,
`validation/`, los baselines, las instantáneas, las concesiones ni ningún registro sellado.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_integration_cost_analysis.py` y
`test_gi_domain_sequence_analysis.py`: las guardas que cuentan los módulos raíz de la aplicación excluyen ese
prefijo y un registro sellado fija ese número (370).
"""
from __future__ import annotations

import pathlib

# P14-09 (`TD-1902`): la memoizacion de este arnes es SENSIBLE A LA LECTURA DEL LINAJE. Varias de estas
# funciones leen, directa o indirectamente, si el nucleo comun activo esta certificado, y esa lectura cambia
# DENTRO del proceso: una prueba marcada `real_core_lineage` ve el estado real y las demas, bajo la vista
# previa de certificacion, ven el previsualizado. Una cache cuya clave no incluye ese estado devuelve el
# valor de la otra lectura, y eso ponia rojos tres controles negativos por una razon que no era el linaje.
# `lineage_sensitive_cache` memoiza igual que `functools.lru_cache` con la lectura dentro de la clave.
import test_core_certification_preview as _preview

#: Lo que esta medición es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = "PROPOSED_EFFECTIVE_MATRIX_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_SCREEN_CHANGED_NO_PARAMETER_CHOSEN"

ROOT = pathlib.Path(__file__).resolve().parent
#: El documento que esta capa GENERA. No se edita a mano: una prueba lo exige igual que los otros generados.
DOCUMENT = "docs/PHASE12_GI_EFFECTIVE_MATRIX.md"

FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: El horizonte de las corridas de respuesta. 60 minutos es el de la etapa 3B y el del laboratorio.
MINUTES = 60
#: El minuto en que cada orden de la sonda se da, para que todas se midan en el mismo sitio.
ORDER_MINUTE = 5

#: Las OCHO columnas que el mandato pide, en su orden literal. No se renumeran ni se traducen.
COLUMNS = (
    "quien_lo_calcula",
    "quien_tiene_autoridad_para_escribirlo",
    "quien_lo_lee",
    "que_mecanismos_lo_modifican",
    "que_ordenes_llegan_al_mecanismo",
    "que_ve_el_usuario",
    "que_queda_registrado",
    "que_dependencias_heredadas_persisten",
)
#: Los ocho PASOS del itinerario de la Fase 9, que NO son estas columnas. Se nombran para que nadie los confunda.
NOT_THE_SAME_AS_THE_NINE_STEPS = (
    "los ocho pasos de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §1 preguntan hasta dónde llegó un dominio en su "
    "itinerario de transferencia; las ocho columnas de este mandato preguntan quién calcula, quién escribe y quién "
    "lee cada cosa hoy. Comparten el número ocho y nada más"
)

#: Las dos clases de fila. Un campo es lo que el residente ve; un dominio es un mecanismo del punto 6 del mandato.
FIELD_ROW, DOMAIN_ROW = "campo_del_laboratorio", "dominio_fisiologico"


# == 0 · las primitivas de medición ===========================================================================
def _adapter():
    import runtime_shadow_families as fam
    return fam.ADAPTERS[FAMILY]


def _event(kind: str, minute: int, action=None, **extra):
    import types
    return types.SimpleNamespace(kind=kind, minute=minute, order_id=f"{kind}-{minute}",
                                 action=action or {}, receipt={}, **extra)


#: Las órdenes que se prueban contra el mecanismo, una por tipo.
#:
#: *[`TD-1750`, 2026-12-31 · LA FORMA DE ESPEJO DE CADA SONDA, MEDIDA CONTRA EL VOCABULARIO DEL MOTOR. El espejo
#: pone en `kind` el `type` de la acción que el motor ejecutó (`runtime_shadow`:
#: `kind = str(action.get("type") or "")`), así que una sonda cuyo `kind` no está en ese vocabulario prueba una
#: forma que **nunca llega**. La de la norepinefrina entregaba `kind = "infusion"` con el fármaco en un campo
#: `drug`, y ni `infusion` ni ese campo existen en `family_parser.NEW_TREATMENT_ACTIONS`: el tipo del motor para
#: este fármaco es `norepinephrine` y la tasa viaja en `rate` con sus `units`. **La cifra publicada no se movía**
#: --el adaptador registrado no mapea ninguna de las dos formas y las dos caen en el mismo hueco declarado--, pero
#: la sonda habría dicho «el mecanismo no responde» de cualquier adaptador que SÍ declarara el lector del tono,
#: porque `runtime_tone_support` lee exactamente ese `kind`. Medido y reparado aquí, en la fuente;
#: `test_phase14_norepinephrine_mechanism::test_h2` y `::test_h3` lo fijan en las dos direcciones.
#: La de la hemostasia prueba `kind = "procedure"`, que **tampoco** existe en ese vocabulario, y eso NO se cambia:
#: ninguna orden de hemostasia existe --el residente pide la interconsulta y el motor realiza la endoscopia por su
#: propio reloj--, de modo que el camino de la orden está vacío y eso es la representación correcta (`TD-1751`,
#: `test_gi_source_control_reach::test_b1`).]*
ORDER_PROBES = {
    "sin_ninguna_orden": (),
    "dos_unidades_de_sangre": (("blood", {"units": 2}, {}),),
    "un_litro_de_cristaloide": (("fluid", {"volume_ml": 1000, "units": 1000}, {}),),
    "oxigeno_al_40_por_ciento": (("oxygen", {}, {"fio2_after": 0.4}),),
    "inhibidor_de_bomba_de_protones": (("ppi", {"drug": "pantoprazole"}, {}),),
    "norepinefrina_a_10_mcg_min": (("norepinephrine", {"type": "norepinephrine", "operation": "start",
                                                       "rate": 10.0, "units": "mcg/min"}, {}),),
    "hemostasia_endoscopica": (("procedure", {"procedure": "endoscopy"}, {}),),
}
#: Las cantidades del núcleo que la sonda compara. Las doce que un campo del laboratorio nombra, más la hemoglobina,
#: que no viaja en `Derived` sino en el canal de estado.
PROBE_QUANTITIES = ("sbp", "dbp", "map", "monitor_rate_bpm", "pulse_rate_bpm", "spo2", "respiratory_rate",
                    "crt_s", "lactate", "consciousness_level", "hb")


@_preview.lineage_sensitive_cache(maxsize=1)
def order_response() -> dict:
    """**Qué mueve cada orden en el núcleo, cantidad por cantidad, con el adaptador REGISTRADO.**

    Es la medición que contesta a la vez dos columnas: qué órdenes llegan al mecanismo (las que el adaptador sabe
    construir) y qué mecanismos mueven cada cantidad (las que la orden mueve). Se corre con los escritores del
    propio adaptador y su perfil comprometido, no con una configuración de estudio.

    Una orden que el adaptador **no representa** sale con `writers = 0` y su hueco declarado: su columna de efecto
    es cero por esa razón y no porque la fisiología no responda. Decirlo es parte de no inflar la medición.
    """
    import clinical_core.integration as integration
    adapter = _adapter()
    out: dict = {}
    for case in CASES:
        anchors = adapter.anchors(case, "midpoint")
        profile = adapter.profile("midpoint")
        base = list(adapter.writers(case, "midpoint"))
        rows: dict = {}
        for label, spec in ORDER_PROBES.items():
            mirrored = [_event(kind, ORDER_MINUTE, action, **extra) for kind, action, extra in spec]
            built, gaps = adapter.interventions(mirrored, None) if mirrored else ([], [])
            trajectory = integration.run(anchors, base + list(built), MINUTES, profile)
            derived = trajectory.derived()[-1].to_dict()
            derived["hb"] = trajectory.states[-1].hb
            rows[label] = {"writers_built": len(built), "gaps": tuple(str(gap) for gap in gaps),
                           "values": {name: derived.get(name) for name in PROBE_QUANTITIES}}
        out[case] = rows
    return {"per_case": out, "minutes": MINUTES, "order_minute": ORDER_MINUTE,
            "the_adapter_declares_it_maps": tuple(adapter.maps), "adapter": adapter.version,
            "what_it_measures": ("el estado del minuto 60 con la orden y sin ella, con los mismos anclajes, el mismo "
                                 "perfil y los mismos escritores de la enfermedad"),
            "status": PROPOSED}


@_preview.lineage_sensitive_cache(maxsize=1)
def quantities_moved_by_each_order() -> dict:
    """`orden -> cantidades que mueve`, derivado de `order_response()`. Un cambio de 0 es que no la mueve."""
    response = order_response()
    out: dict = {}
    for label in ORDER_PROBES:
        if label == "sin_ninguna_orden":
            continue
        moved, writers, gaps = set(), 0, ()
        for case, rows in response["per_case"].items():
            base = rows["sin_ninguna_orden"]["values"]
            row = rows[label]
            writers = max(writers, row["writers_built"])
            gaps = gaps or row["gaps"]
            for name, value in row["values"].items():
                before = base.get(name)
                if isinstance(value, (int, float)) and isinstance(before, (int, float)):
                    if abs(float(value) - float(before)) > 1e-9:
                        moved.add(name)
                elif value != before:
                    moved.add(name)
        out[label] = {"quantities_moved": tuple(sorted(moved)), "writers_built": writers, "gaps": gaps,
                      "reaches_the_mechanism": writers > 0}
    return out


@_preview.lineage_sensitive_cache(maxsize=1)
def core_publication() -> dict:
    """**Todo lo que el núcleo publica por minuto para esta familia**, leído de una corrida y no de una lista.

    Tres sitios distintos, que no se suman a ciegas: los observables DERIVADOS (la vista `Derived`), los CANALES DE
    ESTADO escalares, y los registros estructurados (la auxiliar, el libro de sangre y lo que cada módulo de
    enfermedad anota de sí mismo). Y, aparte, lo que el núcleo **se niega** a calcular para este perfil.
    """
    import clinical_core.integration as integration
    adapter = _adapter()
    case = CASES[0]
    anchors, profile = adapter.anchors(case, "midpoint"), adapter.profile("midpoint")
    trajectory = integration.run(anchors, list(adapter.writers(case, "midpoint")), MINUTES, profile)
    derived = trajectory.derived()[-1].to_dict()
    state = trajectory.states[-1]
    # Lo que VIAJA, no lo que el objeto tiene: los canales se miden sobre la publicación por minuto de la capa
    # declarada (`ShadowSession.state_channels()`), que es lo único que un lector puede pedir. Medirlo con
    # `vars(state.aux)` habría contado campos que no se publican y habría inflado el denominador.
    travelling = live_run()["per_case"][CASES[0]]["core_channels"]
    scalars = {name: value for name, value in travelling.items() if not isinstance(value, dict)}
    structured = {name: tuple(sorted(value)) for name, value in travelling.items() if isinstance(value, dict)}
    refused = {}
    try:
        from clinical_core import derived as core_derived
        core_derived.respiration(state, anchors, profile)
        refused["acid_base"] = None
    except Exception as error:                                  # la negativa ES la medición
        refused["acid_base"] = f"{type(error).__name__}: {str(error)[:160]}"
    return {
        "derived_observables": tuple(sorted(name for name in derived if name != "minute")),
        "state_channels_scalar": tuple(sorted(scalars)),
        "state_channels_structured": {name: fields for name, fields in structured.items()},
        "refuses_for_this_profile": refused,
        "measured_on": case, "minute": MINUTES,
        "how": "clinical_core.integration.run con el adaptador registrado y su perfil comprometido",
        "status": PROPOSED,
    }


@_preview.lineage_sensitive_cache(maxsize=1)
def live_run() -> dict:
    """**Un encuentro real por caso, por el camino de órdenes de la página, con los dos motores corriendo.**

    Se piden los laboratorios de verdad porque la hemoglobina, el lactato y el gas **no existen en la pantalla**
    hasta que alguien los pide. Se recoge lo que el residente vería en un punto de decisión
    (`observation_snapshot.visible`), lo que el estado heredado guarda, lo que el núcleo derivó, sus canales y las
    divergencias que la tabla certificada registró.
    """
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    out: dict = {}
    for case in CASES:
        with ev.shadow(rs.MODE_SHADOW_COMPARE):
            encounter = acceptance.Encounter(case)
            entries = [encounter.order("order a haemoglobin, a lactate and a venous blood gas"),
                       encounter.order("transfuse 2 units of packed red blood cells"),
                       encounter.order("reassess the patient")]
            shadow = encounter.shadow
            minutes = list(getattr(shadow, "minutes", []) or [])
            channels = {}
            reader = getattr(shadow, "state_channels", None)
            if reader is not None:
                try:
                    channels = dict(reader() or {})
                except Exception:
                    channels = {}
            visible = {}
            for entry in entries:
                snapshot = entry.get("observation_snapshot") or {}
                if isinstance(snapshot.get("visible"), dict):
                    visible = dict(snapshot["visible"])
            diagnostics = {}
            for item in encounter.state.get("diagnostic_history") or ():
                for field, value in (item.get("result") or {}).items():
                    diagnostics[field] = value
            last = minutes[-1] if minutes else None
            compared = [item for item in minutes if getattr(item, "compared_against_legacy", False)]
            divergences = [vars(record) for item in compared for record in (item.divergences or ())]
            out[case] = {
                "minute": int(encounter.state.get("sim_time") or 0),
                "visible_at_a_decision_point": visible,
                "legacy_observable": dict(encounter.state.get("observable") or {}),
                "legacy_family_state": {name: (encounter.state.get("family_state") or {}).get(name)
                                        for name in ("hemoglobin", "lactate", "circulation", "endoscopy_at",
                                                     "hemostasis_relief", "perfusion_recovered_min")},
                "diagnostic_results": diagnostics,
                "core_derived": dict(last.derived) if last is not None else {},
                "core_channels": dict(channels.get(int(last.minute)) or {}) if last is not None else {},
                "core_minutes": len(minutes),
                "compared_minutes": tuple(int(item.minute) for item in compared),
                "divergences": divergences,
                "mapping_gaps": tuple(str(gap) for gap in (getattr(shadow, "gaps", ()) or ())),
                "shadow_failures": tuple(f"{item.exception}: {item.message[:80]}"
                                         for item in (getattr(shadow, "failures", ()) or ())),
            }
    return {"per_case": out, "status": PROPOSED,
            "how": "pilot_acceptance.Encounter con el lector congelado, las dos barreras y la sombra en "
                   "shadow_compare; los laboratorios se piden de verdad"}


# == 1 · cuántos campos declara el laboratorio, contados y no copiados ========================================
@_preview.lineage_sensitive_cache(maxsize=1)
def the_labs_declared_fields() -> dict:
    """**Cuántos campos declara el laboratorio hoy**, contados aquí y no copiados del mandato.

    El mandato nombra **17**, y 17 son los de `candidate_lab.bedside.FIELDS`: el denominador de lo que el
    residente ve. Desde P11-06 el laboratorio declara además los campos del **control de la fuente**
    (`candidate_lab.source_effect.SOURCE_FIELDS`), que el residente **no** ve en ninguna pantalla y que por eso
    no entran en los 17 ni en su porcentaje. Las dos cuentas se publican, porque quedarse con una sola haría que
    el porcentaje de integración subiera sin que nada cambiara para el paciente.
    """
    from candidate_lab import bedside
    try:
        from candidate_lab import source_effect
    except Exception as error:
        return {"the_mandate_names": 17, "bedside": len(bedside.FIELDS), "source_effect": None,
                "refused": f"{type(error).__name__}: {error}", "status": PROPOSED}
    extra = tuple(source_effect.SOURCE_FIELDS)
    return {
        "the_mandate_names": 17,
        "what_the_resident_sees": len(bedside.FIELDS),
        "what_the_lab_declares_in_total": len(source_effect.FIELDS),
        "the_source_fields_the_resident_never_sees": tuple(
            {"key": field.key, "label": field.label, "units": field.units, "core_key": field.core,
             "class": field.provenance} for field in extra),
        "how_many_extra": len(extra),
        "they_are_all_from_the_core": all(field.provenance == bedside.FROM_THE_CORE for field in extra),
        "they_are_all_state_channels": all(str(field.core or "").startswith(bedside.STATE_PREFIX)
                                           for field in extra),
        "none_of_the_seventeen_is_missing": tuple(bedside.FIELD_KEYS) == tuple(
            field.key for field in source_effect.FIELDS[:len(bedside.FIELDS)]),
        "the_five_outcomes_of_source_control": tuple(source_effect.THE_FIVE_OUTCOMES),
        "the_only_one_the_lab_can_show": source_effect.THE_ONE_THE_LAB_CAN_SHOW,
        "why_the_other_four_cannot": {name: str(reason)[:200] for name, reason
                                      in source_effect.WHY_THE_OTHER_FOUR_HAVE_NO_OBSERVABLE.items()},
        "why_they_are_not_in_the_seventeen": ("los cuatro son lecturas del laboratorio docente sobre canales de "
                                              "estado; ninguna pantalla del residente los dibuja, así que sumarlos "
                                              "al numerador y al denominador de «lo que el residente ve» mediría "
                                              "otra cosa"),
        "provenance": "candidate_lab.bedside.FIELDS y candidate_lab.source_effect.SOURCE_FIELDS, contados",
        "status": PROPOSED,
    }


# == 1b · de dónde viene cada número del arribo, comprobado en la fuente ======================================
@_preview.lineage_sensitive_cache(maxsize=1)
def provenance_of_the_arrival_numbers() -> dict:
    """**Quién calcula el arribo de un paciente de GI: el caso, o una referencia de la familia.**

    Se mide porque otra línea halló el patrón en otra familia: `clinical_cases.py` no menciona `pump_reserve` ni
    una vez, y el 0,5 que varios documentos atribuyen a `acs_70f_left_main` describe una referencia fija de la
    Fase 2, no al paciente. La columna «quién lo calcula» se llena comprobando la **fuente**, no lo que un
    documento afirme, así que aquí se comprueban las dos cosas que podrían repetir el patrón en GI:

    1. **Qué campos del arribo distinguen de verdad a los dos pacientes de GI** y cuáles valen lo mismo en los dos
       porque son el valor neutro de `runtime_arrival_state.NEUTRAL` o un `None`. Un campo que vale lo mismo en
       los dos pacientes **no** los distingue, lo diga como lo diga el documento que lo nombra.
    2. **Por qué ruta construye el adaptador registrado esas anclas.** Hay dos en el repositorio y no dan lo
       mismo.
    """
    import dataclasses
    import inspect
    import runtime_arrival_state as arrival
    import runtime_shadow_families as fam
    adapter = _adapter()
    per_case = {case: adapter.anchors(case, "midpoint") for case in CASES}
    first, second = (per_case[case] for case in CASES)
    names = tuple(field.name for field in dataclasses.fields(first))
    differ = tuple(name for name in names
                   if repr(getattr(first, name)) != repr(getattr(second, name)) and name != "case_id")
    identical = tuple(name for name in names if name not in differ and name != "case_id")
    neutral = dict(arrival.NEUTRAL)

    # 2 · las dos rutas. La viva es la del adaptador registrado; la otra es la construcción certificada desde la
    #     verdad que el propio caso declara. Construir la segunda aquí NO declara un mapeo: no se toca
    #     CERTIFIED_ARRIVAL_MAPPINGS, que es una decisión metodológica y no un cableado.
    dropped: dict = {}
    for case in CASES:
        truth = fam.arrival_truth(FAMILY, case)
        try:
            from_the_case = fam.anchors_from_truth(case, truth, "midpoint")
        except Exception as error:                      # pragma: no cover - el caso declara los 15 ítems
            dropped[case] = {"refused": f"{type(error).__name__}: {error}"}
            continue
        live = per_case[case]
        dropped[case] = {
            "the_case_declares": {"abg_hco3": truth.get("abg_hco3"), "abg_paco2": truth.get("abg_paco2")},
            "fields_the_two_routes_disagree_on": tuple(
                {"field": field.name, "live_route": repr(getattr(live, field.name)),
                 "route_from_the_cases_own_truth": repr(getattr(from_the_case, field.name))}
                for field in dataclasses.fields(live)
                if repr(getattr(live, field.name)) != repr(getattr(from_the_case, field.name))),
        }

    profile = adapter.profile("midpoint")
    gains = {name: getattr(profile, name, "ABSENT")
             for name in ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")}
    return {
        "clinical_cases_mentions_pump_reserve": pathlib.Path(ROOT / "clinical_cases.py").read_text(
            encoding="utf-8").count("pump_reserve"),
        "the_profile_takes_no_case_id": "case_id" not in inspect.signature(type(adapter).profile).parameters,
        "the_profile_signature": str(inspect.signature(type(adapter).profile)),
        "how_many_anchor_fields": len(names),
        "fields_that_tell_the_two_patients_apart": differ,
        "how_many_tell_them_apart": len(differ),
        "fields_identical_in_both_patients": tuple(
            {"field": name, "value": repr(getattr(first, name)),
             "it_is_the_declared_neutral": name in neutral and getattr(first, name) == neutral[name],
             "it_is_absent": getattr(first, name) is None}
            for name in identical),
        "how_many_are_identical": len(identical),
        "neither_case_declares_anything": dict(first.declared) == {} and dict(second.declared) == {},
        "the_seven_layers_of_arrival": {
            name: {"means": item["means"],
                   "fields_that_tell_the_patients_apart": tuple(f for f in item["fields"] if f in differ),
                   "fields_at_the_neutral_or_absent": tuple(f for f in item["fields"] if f in identical)}
            for name, item in arrival.LAYERS.items()},
        "the_live_route": "clinical_core.legacy_adapter.anchors_from_legacy(legacy_adapter.bank_case(case_id))",
        "gi_declares_a_certified_arrival_mapping": FAMILY in fam.CERTIFIED_ARRIVAL_MAPPINGS,
        "the_certified_mappings_cover": tuple(fam.CERTIFIED_ARRIVAL_MAPPINGS),
        "what_the_live_route_drops": dropped,
        "the_acid_base_gains_of_the_committed_profile": gains,
        "the_refusal_is_a_profile_matter_not_an_anchor_one": all(value is None for value in gains.values()),
        "provenance": ("dataclasses.fields sobre las anclas del adaptador registrado, "
                       "runtime_arrival_state.NEUTRAL y LAYERS, "
                       "runtime_shadow_families.CERTIFIED_ARRIVAL_MAPPINGS y anchors_from_truth, "
                       "inspect.signature del perfil y un conteo sobre clinical_cases.py"),
        "status": PROPOSED,
    }


# == 2 · las filas: los 17 campos y los nueve dominios ========================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def the_rows() -> tuple:
    """Las 26 filas, declaradas desde su fuente y no escritas aquí: 17 campos + 9 dominios."""
    from candidate_lab import bedside
    import test_gi_domain_sequence_analysis as seq
    rows = []
    for field in bedside.FIELDS:
        rows.append({"kind": FIELD_ROW, "key": field.key, "label": field.label, "units": field.units,
                     "group": field.group, "core_key": field.core, "lab_class": field.provenance,
                     "why": field.why,
                     "provenance": "candidate_lab.bedside.FIELDS"})
    for name, domain in seq.DOMAINS.items():
        rows.append({"kind": DOMAIN_ROW, "key": name, "label": domain["mandate_name"],
                     "units": "", "group": "", "core_key": None,
                     "app_fields": tuple(domain["app_fields"]), "core_fields": tuple(domain["core_fields"]),
                     "core_where": domain["core_where"], "legacy_site": domain["legacy_site"],
                     "candidate_layer": domain["candidate_layer"],
                     "transferred_today": domain["transferred_today"],
                     "provenance": "test_gi_domain_sequence_analysis.DOMAINS (los nueve del punto 6 del mandato "
                                   "del 2026-12-29, en su orden)"})
    return tuple(rows)


def _row(key: str) -> dict:
    return next(row for row in the_rows() if row["key"] == key)


def _fields_of(row: dict) -> tuple:
    """Los campos de la aplicación con que se mide esta fila. Un campo es él mismo; un dominio, los suyos."""
    return (row["key"],) if row["kind"] == FIELD_ROW else tuple(row.get("app_fields") or ())


#: *[`TD-1004`, 2026-12-31 · LOS CUATRO PREFIJOS CON QUE UN CAMPO DEL LABORATORIO NOMBRA SU CANTIDAD DEL NÚCLEO.
#: Esta matriz se escribió (P12-01) cuando `candidate_lab.bedside` sólo usaba `state:` y nombres pelados, y resolvía
#: el prefijo a mano, en una línea, con `state:` escrito dentro. Después el laboratorio creció tres prefijos más y
#: tres clases de procedencia más --`gas:` (P11-02), `label:` (P13-03, P13-05) y `setting:` (P14-01)--, y esta capa
#: siguió sin conocerlos: una clave prefijada nunca coincide con el nombre de lo que el núcleo publica, así que
#: `core_produces` salía **False** para toda celda con un prefijo nuevo, aunque el núcleo sí produjera la cantidad.
#: Efecto medido: `mental_status` salía «sólo el heredado» cuando el núcleo publica `consciousness_level`, y
#: `substitution_watch` llegó a declarar una sustitución silenciosa en la misma fila en la que su propio campo
#: `the_core_computes_this_quantity` decía `False` --una contradicción dentro de una fila, no un juicio clínico--.
#: La resolución vive ahora en UN sitio, lee los prefijos **del propio laboratorio** y no los escribe aquí.]*
def _core_prefixes() -> tuple:
    """Los prefijos declarados por `candidate_lab.bedside`, leídos de allí. Si añade uno, esta capa falla cerrado."""
    from candidate_lab import bedside
    return (bedside.STATE_PREFIX, bedside.GAS_PREFIX, bedside.SETTING_PREFIX, bedside.LABEL_PREFIX)


def _core_name(core_key: str) -> str:
    """El nombre de la cantidad, sin el prefijo con que el campo declara de qué clase de cosa se trata."""
    for prefix in _core_prefixes():
        if str(core_key).startswith(prefix):
            return str(core_key)[len(prefix):]
    return str(core_key)


#: Qué dicen de «¿produce el núcleo la cantidad de esta fila?» las seis clases de procedencia del laboratorio. No se
#: decide aquí: cada una lo declara en `bedside`, con su medición al lado, y aquí sólo se lee.
#:   * del núcleo, y del núcleo bajo una decisión abierta: sí, la cantidad entera;
#:   * el número del núcleo con la regla de etiqueta del heredado: sí, **el número**; la palabra no es suya;
#:   * el núcleo produce OTRA cantidad: no esta. Un ajuste de soporte no cuenta entre los observables que gobierna;
#:   * se niega para este perfil: no, y la negativa tiene nombre;
#:   * no producida: no, y es un hueco del modelo.
def _core_produces_the_quantity(lab_class: str) -> bool:
    from candidate_lab import bedside
    return lab_class in (bedside.FROM_THE_CORE, bedside.FROM_THE_CORE_UNDER_AN_OPEN_DECISION,
                         bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE)


#: *[`TD-1004`: DE QUÉ NÚMERO DEL NÚCLEO SALE CADA ETIQUETA, medido y no escrito a mano. Una clave `label:` no
#: nombra una cantidad que el núcleo publique: nombra la **palabra**, y el número que esa palabra traduce se llama
#: de otro modo (`crt_s`, `consciousness_level`). La capa declarada que construye cada etiqueta publica ese número
#: **al lado** de la palabra, en el mismo diccionario, así que la correspondencia se obtiene preguntándoselo a ella
#: con una sonda: qué número de los que se le dan vuelve a salir junto a la etiqueta. Si esa capa dejara de
#: publicarlo, o cambiara de nombre, esto devuelve `None` y `problems()` lo dice en vez de callarlo.]*
@_preview.lineage_sensitive_cache(maxsize=1)
def _label_numbers() -> dict:
    import runtime_shadow_families as rsf
    #: *[`TD-1800`, 2026-12-31: la sonda gana el canal `V` y la tercera lectura de etiqueta. El trabajo respiratorio
    #: pasó a `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` (P14-03) porque la carga respiratoria de esta familia es su
    #: circulación, que la tabla certificada del núcleo declara `exact` contra `state.V`; sin esta entrada,
    #: `problems()` decía que la clase afirma que el núcleo produce la cantidad y ninguna corrida publica su clave,
    #: que es exactamente la contradicción que esta capa existe para encontrar --y aquí la encontró.]*
    probe = {"crt_s": 2.5, "consciousness_level": 1, "V": -300.0}
    #: Los argumentos que cada lectura necesita además del minuto. Las dos primeras no necesitan ninguno.
    extra = {"work_of_breathing_reading": {"family": "gi_bleed", "authored_word": "Normal"}}
    out: dict = {}
    for builder in ("perfusion_labels", "consciousness_reading", "work_of_breathing_reading"):
        make = getattr(rsf, builder, None)
        if make is None:
            continue
        try:
            payload = make(dict(probe), **extra.get(builder, {}))
        except Exception:
            payload = None
        if not payload:
            continue
        numbers = tuple(name for name in payload if name in probe)
        for name in payload:
            if name in _lab_field_keys() and len(numbers) == 1:
                out[name] = numbers[0]
    return out


def _lab_field_keys() -> frozenset:
    from candidate_lab import bedside
    return frozenset(bedside.BY_KEY)


# == 2 · columna 1 · quién lo calcula =========================================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def who_computes() -> dict:
    """**Quién produce el número de cada fila**: el núcleo común, el motor heredado, los dos, o nadie.

    No se declara: se mide. Para el núcleo, qué publica una corrida del adaptador registrado y qué se niega a
    publicar. Para el heredado, si el campo existe en el estado del encuentro o en el resultado de un examen.
    """
    from candidate_lab import bedside
    published = core_publication()
    run = live_run()["per_case"][CASES[0]]
    legacy_observable = set(run["legacy_observable"])
    legacy_diagnostics = set(run["diagnostic_results"])
    legacy_hidden = {name for name, value in run["legacy_family_state"].items() if value is not None}
    derived = set(published["derived_observables"])
    scalars = set(published["state_channels_scalar"])
    structured = published["state_channels_structured"]
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        core_keys, core_where = [], []
        if row["kind"] == FIELD_ROW:
            field = bedside.BY_KEY[row["key"]]
            if field.core:
                core_keys.append(field.core)
            core_class = field.provenance
        else:
            # Las claves del núcleo de un dominio se DERIVAN de las de sus campos, que es donde el laboratorio ya
            # las declara, y sólo se cae en `core_fields` para un campo que ningún campo del panel cubre. Tomarlas
            # de `core_fields` habría dicho que el núcleo no produce la hemoglobina, cuando lo que pasa es que no
            # viaja en la vista `Derived` sino en un canal de estado.
            for name in fields:
                if name in bedside.BY_KEY and bedside.BY_KEY[name].core:
                    core_keys.append(bedside.BY_KEY[name].core)
            core_keys = core_keys or list(row.get("core_fields") or ())
            core_where = [row["core_where"]]
            core_class = None
        for key in core_keys:
            name = _core_name(key)
            core_where.append("clinical_core.derived.Derived." + name if name in derived
                              # `TD-1004`: un AJUSTE DE SOPORTE no es un canal, y el núcleo mismo lo dice
                              # («fio2 is a support setting, not a channel», `clinical_core.state.CoreState`).
                              else ("el ajuste de soporte `" + name + "` que la capa declarada publica por minuto, "
                                    "que no cuenta entre los observables que el núcleo gobierna")
                              if str(key).startswith(bedside.SETTING_PREFIX) and name in scalars
                              else "el canal de estado `" + name + "` que la capa declarada publica por minuto"
                              if name in scalars
                              else ("la etiqueta que la capa declarada deriva de `"
                                    + str(_label_numbers().get(name)) + "`, el número del núcleo, con la regla del "
                                    "motor heredado fijada contra su fuente por el AST")
                              if str(key).startswith(bedside.LABEL_PREFIX)
                              else "el gas del núcleo, que `derived.respiration` lee aparte de la trayectoria"
                              if str(key).startswith(bedside.GAS_PREFIX)
                              else "no lo publica ninguna de las dos vías")
        in_legacy = tuple(sorted(set(fields) & legacy_observable))
        in_diagnostics = tuple(sorted(set(fields) & legacy_diagnostics))
        in_hidden = tuple(sorted(set(fields) & legacy_hidden))
        # `TD-1004`: quién produce la cantidad lo dice la CLASE que el laboratorio declara para el campo, no la
        # coincidencia del nombre de una clave prefijada con lo que una corrida publica. La coincidencia se sigue
        # midiendo, abajo, como control: `problems()` la compara con la clase y nombra el desacuerdo.
        if row["kind"] == FIELD_ROW:
            core_produces = _core_produces_the_quantity(core_class)
        else:
            core_produces = any(_core_produces_the_quantity(bedside.BY_KEY[name].provenance)
                                for name in fields if name in bedside.BY_KEY) or (
                bool(core_keys) and all(_core_name(key) in (derived | scalars) for key in core_keys))
        if core_produces and (in_legacy or in_diagnostics or in_hidden):
            verdict = "LOS_DOS_MOTORES"
        elif core_produces:
            verdict = "SOLO_EL_NUCLEO_COMUN"
        elif in_legacy or in_diagnostics or in_hidden:
            verdict = "SOLO_EL_MOTOR_HEREDADO"
        else:
            verdict = "NINGUNO_DE_LOS_DOS"
        out[row["key"]] = {
            "verdict": verdict,
            "core_keys": tuple(core_keys), "core_where": tuple(core_where),
            "core_class_in_the_lab": core_class,
            "legacy_in_state_observable": in_legacy,
            "legacy_only_as_a_diagnostic_result": in_diagnostics,
            "legacy_only_in_the_hidden_family_state": in_hidden,
            "the_core_has_a_place_but_no_reachable_writer": (
                tuple(sorted(structured.get("disease") or ())) if row["key"] in (
                    "definitive_source_control", "deterioration_recovery_relapse") else ()),
            "the_core_publishes_the_name_this_key_resolves_to": tuple(
                name for name in (_label_numbers().get(_core_name(key), _core_name(key)) for key in core_keys)
                if name in (derived | scalars)),
            "the_number_each_label_translates": tuple(
                (_core_name(key), _label_numbers().get(_core_name(key)))
                for key in core_keys if str(key).startswith(bedside.LABEL_PREFIX)),
            "core_refuses": published["refuses_for_this_profile"].get("acid_base")
            if (row["kind"] == FIELD_ROW and core_class == bedside.REFUSED_FOR_THIS_PROFILE)
            or row["key"] == "respiration_and_acid_base" else None,
            "provenance": ("core_publication() sobre una corrida del adaptador registrado; live_run() sobre un "
                           "encuentro real por el camino de órdenes"),
        }
    return out


# == 3 · columna 2 · quién tiene autoridad para escribirlo ====================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def who_may_write() -> dict:
    """**Quién puede escribir el valor de cada fila hoy**, y dónde tendría que escribirlo.

    El único mecanismo de escritura que existe escribe `state["observable"]` y comprueba que no mueve nada fuera de
    su dominio. Una fila cuyo campo **no vive** en `observable` no tiene hoy ningún sitio donde escribirse: el
    laboratorio se recalcula a pedido desde el estado oculto de la familia cada vez que alguien pide el examen.
    """
    import runtime_authority as ra
    import runtime_pressure_grant as grant
    import runtime_shadow as rs
    run = live_run()["per_case"][CASES[0]]
    observable = set(run["legacy_observable"])
    live = dict(grant.LIVE_GRANT)
    grant_domain = tuple(live.get("domain") or ())
    grant_id = str(live.get("grant_id") or live.get("id") or "")
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        in_observable = tuple(sorted(set(fields) & observable))
        outside = tuple(sorted(set(fields) - observable))
        in_domain = tuple(sorted(set(fields) & set(ra.AUTHORITY_DOMAIN)))
        if in_domain:
            holder = "AUTORIDAD_VIVA_DE_DESARROLLO_DE_PRESION_DE_GI"
            where = "runtime_authority.AuthoritySite._reassertion -> state['observable']"
        elif in_observable and not outside:
            holder = "SOLO_EL_MOTOR_HEREDADO_HAY_SITIO_PERO_NO_CONCESION"
            where = "state['observable'], que la autoridad ya sabe escribir; ninguna concesión nombra este campo"
        else:
            holder = "SOLO_EL_MOTOR_HEREDADO_Y_NO_HAY_SITIO_DONDE_ESCRIBIR"
            where = ("el estado OCULTO de la familia o el resultado que `family_engine::_diagnostic` recalcula a "
                     "pedido: ningún mecanismo de autoridad escribe ahí hoy")
        out[row["key"]] = {
            "who": holder, "where_a_core_value_would_land": where,
            "fields_in_state_observable": in_observable,
            "fields_with_no_write_site": outside,
            "inside_the_live_grant_domain": in_domain,
            "grant": grant_id if in_domain else None,
            "grant_domain": grant_domain,
            "grant_cases": tuple(live.get("cases") or ()),
            "COMMON_CORE_RUNTIME_AUTHORITY": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "provenance": ("runtime_authority.AUTHORITY_DOMAIN, runtime_pressure_grant.LIVE_GRANT y el "
                           "`state['observable']` de un encuentro real medido en live_run()"),
        }
    return out


# == 4 · columna 3 · quién lo lee =============================================================================
#: Los campos extra que sólo los dominios nombran y que ningún campo del laboratorio cubre.
EXTRA_DOMAIN_FIELDS = ("endoscopy_at", "hemostasis_relief", "perfusion_recovered_min")


@_preview.lineage_sensitive_cache(maxsize=1)
def field_census() -> dict:
    """El censo de lectores **por campo**, con la máquina publicada y sin cambiarla.

    `test_integration_cost_analysis.reader_sites()` cuenta los sitios de lectura del dominio que su constante
    `FIELDS` nombra. Aquí se la llama una vez por campo, con esa constante sustituida, y el resultado se **suma**
    por dominio. Que sumar los campos dé lo mismo que censar el dominio de una vez se comprueba con el dominio de
    presión, que es el control: es el único ya transferido y su censo publicado es la referencia.

    LÍMITE DECLARADO, el mismo de la máquina publicada: censa los **módulos raíz** de la aplicación, no los
    paquetes. `candidate_lab/`, `perfusion_view/` y `physiology_view/` no entran en esta cuenta.
    """
    from unittest import mock
    import test_integration_cost_analysis as cost
    from candidate_lab import bedside
    sources = cost.application_modules()
    per_field: dict = {}
    for name in tuple(dict.fromkeys(list(bedside.FIELD_KEYS) + list(EXTRA_DOMAIN_FIELDS))):
        with mock.patch.object(cost, "FIELDS", (name,)):
            sites = cost.reader_sites(sources)
        per_field[name] = dict(sites)
    with mock.patch.object(cost, "FIELDS", ("sbp", "dbp", "map")):
        control = cost.reader_sites(sources)
    union = {}
    for name in ("sbp", "dbp", "map"):
        for site, reads in per_field[name].items():
            union[site] = union.get(site, 0) + reads
    return {"per_field": per_field, "modules_walked": len(sources),
            "control_pressure_domain": {"sites_measured_in_one_pass": len(control),
                                        "sites_from_summing_the_three_fields": len(union),
                                        "reads_in_one_pass": sum(control.values()),
                                        "reads_from_summing": sum(union.values()),
                                        "they_agree": len(control) == len(union)
                                        and sum(control.values()) == sum(union.values())},
            "what_it_counts": "los módulos raíz de la aplicación sin prefijo `test_`; los paquetes NO entran",
            "status": PROPOSED}


@_preview.lineage_sensitive_cache(maxsize=1)
def who_reads() -> dict:
    """**Quién lee cada fila**: el censo del árbol, los lectores enrutados y los que pueden ver el valor COMÚN.

    Las tres cosas son distintas y no se suman. Un sitio del censo lee el campo del estado heredado. Un lector
    *enrutado* pide el valor a la vista, que hoy le devuelve **siempre** el heredado. Un lector al que la vista
    tiene permitido darle el valor del núcleo es la tercera cosa, y hoy no hay ninguno en ninguna vista.
    """
    import observable_view as ov
    import perfusion_view as rv
    import physiology_view as pv
    from candidate_lab import bedside
    census = field_census()["per_field"]
    views = {"sbp": pv, "dbp": pv, "map": pv, "crt": rv, "mental_status": ov}
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        sites: dict = {}
        for name in fields:
            for site, reads in (census.get(name) or {}).items():
                sites[site] = sites.get(site, 0) + reads
        routed, common = {}, {}
        for name in fields:
            module = views.get(name)
            if module is None:
                continue
            routed[name] = tuple(sorted(dict(getattr(module, "ROUTED_READERS", {}) or {})))
            common[name] = tuple(sorted(getattr(module, "COMMON_VIEW_READERS", ()) or ()))
        lab_reads = tuple(name for name in fields
                          if name in bedside.BY_KEY and bedside.BY_KEY[name].core is not None)
        out[row["key"]] = {
            "census_sites": len(sites), "census_modules": len({site.split("::", 1)[0] for site in sites}),
            "census_reads": sum(sites.values()),
            "routed_readers_per_field": routed,
            "readers_allowed_the_common_value": common,
            "readers_allowed_the_common_value_in_total": sum(len(item) for item in common.values()),
            "the_lab_reads_a_core_value_for": lab_reads,
            "provenance": ("field_census() con la máquina de `test_integration_cost_analysis`; "
                           "`ROUTED_READERS` y `COMMON_VIEW_READERS` leídos de las tres vistas publicadas; "
                           "`candidate_lab.bedside.FIELDS` para el laboratorio"),
        }
    return out


# == 5 · columnas 4 y 5 · qué mecanismos lo modifican y qué órdenes llegan ====================================
#: De qué cantidad del núcleo depende cada campo, para poder leer la respuesta medida. Un campo que el núcleo no
#: produce no tiene cantidad y su celda lo dice.
QUANTITY_OF_FIELD = {"sbp": "sbp", "dbp": "dbp", "map": "map", "hr": "monitor_rate_bpm", "spo2": "spo2",
                     "respiratory_rate": "respiratory_rate", "crt": "crt_s", "lactate_mmol_l": "lactate",
                     "hemoglobin_g_dl": "hb", "mental_status": "consciousness_level"}


@_preview.lineage_sensitive_cache(maxsize=1)
def what_moves_it() -> dict:
    """**Qué mecanismos mueven cada fila y con qué órdenes**, medido sobre el núcleo y sobre el motor heredado.

    Del núcleo: la respuesta medida por `order_response()`, orden por orden. Del heredado: el sitio que produce el
    campo, leído del código. Una fila que ninguna orden mueve lo dice, y se distingue de una que ninguna orden
    **alcanza**: lo primero es fisiología, lo segundo es un hueco de mapeo.
    """
    from candidate_lab import bedside
    moved = quantities_moved_by_each_order()
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        quantities = tuple(sorted({QUANTITY_OF_FIELD[name] for name in fields if name in QUANTITY_OF_FIELD}))
        orders_that_move, orders_that_reach, orders_not_mapped = [], [], []
        for label, record in moved.items():
            if record["reaches_the_mechanism"]:
                orders_that_reach.append(label)
                if set(quantities) & set(record["quantities_moved"]):
                    orders_that_move.append(label)
            else:
                orders_not_mapped.append(label)
        if row["kind"] == FIELD_ROW:
            field = bedside.BY_KEY[row["key"]]
            core_mechanism = field.why if field.core else None
            legacy_site = ("family_engine.py::_surface" if row["key"] in set(
                run_legacy_surface_fields()) else "family_engine.py::_diagnostic (recalculado a pedido)"
                if row["key"] in ("hemoglobin_g_dl", "lactate_mmol_l", "ph", "pco2_mm_hg", "bicarbonate_mmol_l")
                else "no lo produce ningún sitio medido")
        else:
            core_mechanism = row["core_where"]
            legacy_site = row["legacy_site"]
        out[row["key"]] = {
            "core_quantities": quantities,
            "core_mechanism": core_mechanism,
            "legacy_mechanism": legacy_site,
            "orders_that_reach_the_core_mechanism": tuple(sorted(orders_that_reach)),
            "orders_the_adapter_does_not_represent": tuple(sorted(orders_not_mapped)),
            "orders_that_actually_move_this_row_in_the_core": tuple(sorted(orders_that_move)),
            "nothing_moves_it": bool(quantities) and not orders_that_move,
            "no_core_quantity_to_move": not quantities,
            "provenance": ("order_response(): 60 minutos con la orden y sin ella, con el adaptador registrado; "
                           "el sitio heredado leído de `family_engine.py`"),
        }
    return out


@_preview.lineage_sensitive_cache(maxsize=1)
def run_legacy_surface_fields() -> tuple:
    """Los campos que `family_engine::_surface` escribe en `state["observable"]`, medidos sobre un encuentro real.

    Es la lista que decide qué fila tiene sitio de escritura, y no se copia: se lee del estado que el motor dejó.
    """
    run = live_run()["per_case"][CASES[0]]
    return tuple(sorted(run["legacy_observable"]))


# == 6 · columna 6 · qué ve el usuario ========================================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def what_the_user_sees() -> dict:
    """**Qué ve el residente de cada fila, y de qué motor es el número que ve.** Medido sobre un encuentro real.

    Tres caminos distintos, y la diferencia importa: lo que aparece en la instantánea de un punto de decisión
    (`observation_snapshot.visible`), lo que sólo llega **cuando alguien lo pide** como resultado de un examen, y lo
    que está en el estado pero no en la instantánea. El motor del número se lee de la vista, que hoy devuelve
    siempre el heredado salvo en un minuto que la autoridad comprometió.
    """
    import physiology_view as pv
    run = live_run()["per_case"][CASES[0]]
    visible = set(run["visible_at_a_decision_point"])
    diagnostics = set(run["diagnostic_results"])
    observable = set(run["legacy_observable"])
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        in_snapshot = tuple(sorted(set(fields) & visible))
        on_request = tuple(sorted((set(fields) & diagnostics) - visible))
        in_state_only = tuple(sorted((set(fields) & observable) - visible - diagnostics))
        unseen = tuple(sorted(set(fields) - visible - diagnostics - observable))
        engines = {}
        for name in in_snapshot + on_request + in_state_only:
            engines[name] = pv.engine_of_state(run_state_for(CASES[0]), name) if name in pv.FIELDS \
                else "LEGACY_ENGINE"
        out[row["key"]] = {
            "in_the_decision_point_snapshot": in_snapshot,
            "only_when_the_resident_asks_for_it": on_request,
            "in_the_state_but_not_in_the_snapshot": in_state_only,
            "the_resident_never_sees_it": unseen,
            "engine_of_the_number_shown": engines,
            "the_pressure_view_mode_by_default": pv.mode({}),
            "the_provenance_mark_mode_by_default": pv.mark_mode({}),
            "provenance": ("live_run(): `observation_snapshot.visible`, `state['diagnostic_history']` y "
                           "`state['observable']` de un encuentro real; el motor por `physiology_view."
                           "engine_of_state`"),
        }
    return out


@_preview.lineage_sensitive_cache(maxsize=2)
def run_state_for(case: str) -> dict:
    """El estado heredado tal como quedó en la corrida medida, para preguntarle a la vista por su motor."""
    run = live_run()["per_case"][case]
    return {"observable": dict(run["legacy_observable"]), "sim_time": run["minute"]}


# == 7 · columna 7 · qué queda registrado =====================================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def what_is_recorded() -> dict:
    """**Qué queda registrado de cada fila**: la tabla de comparación CERTIFICADA y lo que una corrida escribió.

    `clinical_core.comparison.VARIABLES` es la tabla que decide qué se compara entre los dos motores y qué queda en
    el registro de divergencias. Se **lee**, no se reconstruye. Una cantidad que la tabla no nombra no tiene
    registro de divergencia por más que los dos motores la produzcan, y eso es lo que esta columna dice.
    """
    from clinical_core import comparison
    run = live_run()["per_case"][CASES[0]]
    table = {variable.name: variable.kind for variable in comparison.VARIABLES}
    comparable = {name for name, kind in table.items() if kind not in ("core_only", "legacy_only")}
    recorded = {str(item["variable"]) for item in run["divergences"]}
    #: Cómo se llama cada campo del laboratorio en la tabla certificada. Donde no hay nombre, no hay comparación.
    named = {"sbp": "sbp", "dbp": "dbp", "map": "map", "hr": "hr", "spo2": "spo2",
             "respiratory_rate": "respiratory_rate", "crt": "crt_s", "lactate_mmol_l": "lactate_mmol_l",
             "hemoglobin_g_dl": "hb_g_dl", "mental_status": "consciousness_level"}
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        in_table = tuple(sorted({named[name] for name in fields if name in named}))
        out[row["key"]] = {
            "named_in_the_certified_comparison_table": in_table,
            "comparable_there": tuple(sorted(name for name in in_table if name in comparable)),
            "a_divergence_was_recorded_in_this_run": tuple(sorted(name for name in in_table if name in recorded)),
            "no_record_of_either_engine": not in_table,
            "compared_minutes_in_this_run": run["compared_minutes"],
            "what_the_record_is": ("`runtime_shadow_families.divergence_records` escribe un "
                                  "`ShadowDivergenceRecord` por variable de la tabla certificada que no coincide, "
                                  "con el valor de cada motor, su dominio y su clasificación"),
            "provenance": "clinical_core.comparison.VARIABLES leída; live_run() para las divergencias escritas",
        }
    return out


# == 8 · columna 8 · qué dependencias heredadas persisten =====================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def legacy_dependencies() -> dict:
    """**Qué del motor heredado sigue en pie para cada fila.** Tres cosas que no se suman.

    El sitio que produce el valor, los sitios que lo leen, y si el mecanismo heredado se **retiró**. Hoy no se ha
    retirado ninguno: la autoridad de presión **escribe encima** del refresco del motor y no lo sustituye, así que
    un encuentro sin autoridad vuelve a ver el mecanismo heredado entero.
    """
    import runtime_authority as ra
    readers = who_reads()
    writers = who_may_write()
    moves = what_moves_it()
    out: dict = {}
    for row in the_rows():
        fields = _fields_of(row)
        in_domain = tuple(sorted(set(fields) & set(ra.AUTHORITY_DOMAIN)))
        out[row["key"]] = {
            "the_legacy_site_that_produces_it": moves[row["key"]]["legacy_mechanism"],
            "legacy_reader_sites_in_the_root_tree": readers[row["key"]]["census_sites"],
            "legacy_reader_modules": readers[row["key"]]["census_modules"],
            "the_legacy_mechanism_was_retired": False,
            "why_not": ("ningún mecanismo heredado de esta familia se ha retirado: donde hay autoridad, ésta "
                        "ESCRIBE ENCIMA del refresco del motor (`runtime_authority.AuthoritySite._reassertion`) y "
                        "no lo sustituye, de modo que un encuentro sin autoridad vuelve a ver el mecanismo "
                        "heredado entero"),
            "overwritten_not_replaced_in_this_row": bool(in_domain),
            "the_value_the_resident_reads_is_the_legacy_one_unless": (
                "la autoridad viva comprometió ESE minuto y ESE campo" if in_domain else
                "siempre: ninguna concesión nombra este campo"),
            "provenance": "who_reads(), who_may_write() y la lectura de `runtime_authority.AuthoritySite`",
        }
    return out


# == 9 · la matriz ============================================================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def matrix() -> dict:
    """Las 26 filas por las ocho columnas, cada celda con su procedencia. Nada se copia a mano."""
    columns = {
        "quien_lo_calcula": who_computes(),
        "quien_tiene_autoridad_para_escribirlo": who_may_write(),
        "quien_lo_lee": who_reads(),
        "que_mecanismos_lo_modifican": what_moves_it(),
        "que_ordenes_llegan_al_mecanismo": what_moves_it(),
        "que_ve_el_usuario": what_the_user_sees(),
        "que_queda_registrado": what_is_recorded(),
        "que_dependencias_heredadas_persisten": legacy_dependencies(),
    }
    rows = []
    for row in the_rows():
        cells = {name: columns[name][row["key"]] for name in COLUMNS}
        rows.append({"row": row, "cells": cells})
    return {"record_type": "PHASE12_GI_EFFECTIVE_MATRIX", "rows": rows, "columns": COLUMNS,
            "fields": sum(1 for row in the_rows() if row["kind"] == FIELD_ROW),
            "domains": sum(1 for row in the_rows() if row["kind"] == DOMAIN_ROW),
            "not_the_same_as_the_nine_steps": NOT_THE_SAME_AS_THE_NINE_STEPS,
            "status": PROPOSED}


# == 10 · el primer hallazgo: lo que el núcleo calcula y la aplicación no lee ==================================
#: Lo que esta capa cuenta como «la aplicación lo lee». Las dos cuentas se publican porque miden cosas distintas y
#: quedarse con una sola infla o desinfla el porcentaje.
READ_BY_THE_ROOM = "la_sala_del_residente"
READ_BY_THE_FACULTY_LAB = "el_laboratorio_docente"


@_preview.lineage_sensitive_cache(maxsize=1)
def lab_reads_outside_the_panel() -> frozenset:
    """Qué cantidades del núcleo lee el laboratorio **fuera** del panel de 17 celdas, medido en su propio código.

    Se busca el nombre de la HOJA tal como un lector la pediría —`"N"`, `["shed_ml"]`, `("gi_haemorrhage")`— en
    las fuentes de `candidate_lab/`. Nombrar el GRUPO (`"blood"`) no cuenta como leer sus nueve campos: contarlos
    así habría dicho que el laboratorio lee todo el libro de sangre cuando sólo usa la sangre derramada. Es una
    COTA INFERIOR declarada: un nombre construido en tiempo de ejecución no se vería. Se mide en vez de
    declararse a mano para que añadir una lectura al laboratorio no deje esta cuenta afirmando otra cosa.
    """
    published = core_publication()
    names = set(published["state_channels_scalar"])
    leaves = {leaf: f"{group}.{leaf}" for group, items in published["state_channels_structured"].items()
              for leaf in items}
    found, generic = set(), set()
    # Primero, lo que el laboratorio DECLARA leer fuera del panel de 17: los campos del control de la fuente
    # nombran su canal en su propio `core_key` (`state:blood.shed_ml`, `state:V`, ...). Una declaración es mejor
    # evidencia que un barrido de texto, así que se lee primero y el barrido sólo añade.
    try:
        from candidate_lab import source_effect
        for field in source_effect.SOURCE_FIELDS:
            key = str(field.core or "")
            if key.startswith("state:"):
                found.add(key[len("state:"):])
    except Exception:                                   # sin el módulo, queda sólo el barrido textual
        pass
    for path in sorted((ROOT / "candidate_lab").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        for name in names:
            if f'"{name}"' in source or f"'{name}'" in source:
                found.add(name)
        for leaf, value in leaves.items():
            if f'"{leaf}"' in source or f"'{leaf}'" in source:
                found.add(value)
        for group in published["state_channels_structured"]:
            if f'"{group}"' in source or f"'{group}'" in source:
                generic.update(value for value in leaves.values() if value.startswith(group + "."))
    return {"read_by_name": frozenset(found),
            "the_group_is_named_so_it_may_be_read_generically": frozenset(generic - found),
            "what_this_is": ("`read_by_name` es una COTA INFERIOR de lo que el laboratorio lee y, por tanto, "
                             "`not_read` es una COTA SUPERIOR. El segundo conjunto son las hojas cuyo GRUPO el "
                             "laboratorio nombra sin nombrarlas a ellas: el registro de enfermedad se recorre "
                             "módulo a módulo sin escribir `gi_haemorrhage`, y del libro de sangre sólo se indexa "
                             "la sangre derramada. Se publican los dos en vez de elegir uno")}


@_preview.lineage_sensitive_cache(maxsize=1)
def computed_but_not_read() -> dict:
    """**Qué calcula el núcleo para esta familia que la aplicación NO lee.** Lo que el mandato prohíbe contar.

    Dos denominadores, porque son dos preguntas: lo que llega a la **sala del residente** (sólo por la autoridad
    viva, que escribe `state["observable"]` en un minuto comprometido) y lo que lee **cualquier parte** de la
    aplicación, el laboratorio docente incluido. Los dos no coexisten en un proceso: la compuerta del laboratorio
    rechaza un proceso que nombre una bandera de autoridad.
    """
    import runtime_authority as ra
    from candidate_lab import bedside
    published = core_publication()
    derived = set(published["derived_observables"])
    scalars = set(published["state_channels_scalar"])
    structured = {f"{group}.{name}" for group, names in published["state_channels_structured"].items()
                  for name in names}
    everything = derived | scalars | structured
    room = set(ra.AUTHORITY_DOMAIN)
    lab = set()
    for field in bedside.FIELDS:
        if field.core:
            lab.add(field.core.split(":", 1)[1] if field.core.startswith("state:") else field.core)
    outside = lab_reads_outside_the_panel()
    lab_outside_the_panel = set(outside["read_by_name"])
    generic = set(outside["the_group_is_named_so_it_may_be_read_generically"])
    # Un campo que declara un canal MÁS FINO que el que la publicación nombra —`disease.gi_haemorrhage.
    # bleeding_fraction` frente a `disease.gi_haemorrhage`— lee ese canal. Sin normalizarlo, el mismo registro
    # saldría a la vez como leído y como no leído, y la cuenta de «lo que nadie lee» sería falsa por arriba.
    for name in sorted(lab_outside_the_panel):
        for leaf in everything:
            if name.startswith(leaf + "."):
                lab_outside_the_panel.add(leaf)
    return {
        "everything_the_core_publishes_per_minute": tuple(sorted(everything)),
        "how_many": len(everything),
        "derived_observables": tuple(sorted(derived)),
        "state_channels_scalar": tuple(sorted(scalars)),
        "state_channels_structured": tuple(sorted(structured)),
        READ_BY_THE_ROOM: {
            "reads": tuple(sorted(room)),
            "how_many": len(room),
            "not_read": tuple(sorted(everything - room)),
            "how_many_not_read": len(everything - room),
            "and_only_when": ("la autoridad viva de desarrollo comprometió ese minuto, en los dos casos de GI, en "
                              "el entorno de desarrollo y bajo su concesión; fuera de eso la sala no lee NINGUNA "
                              "cantidad del núcleo"),
        },
        READ_BY_THE_FACULTY_LAB: {
            # Se cuenta contra el denominador publicado: un nombre más fino que el que la publicación lleva
            # (`disease.gi_haemorrhage.bleeding_fraction`) ya cuenta por su hoja y no se suma dos veces.
            "reads": tuple(sorted((lab | lab_outside_the_panel) & everything)),
            "how_many": len((lab | lab_outside_the_panel) & everything),
            "reads_a_finer_channel_than_the_publication_names": tuple(
                sorted((lab | lab_outside_the_panel) - everything)),
            "not_read": tuple(sorted(everything - lab - lab_outside_the_panel)),
            "how_many_not_read": len(everything - lab - lab_outside_the_panel),
            "and_only_when": ("las cinco condiciones de proceso de `candidate_lab.decide` se cumplen y la cuenta "
                              "es docente; la compuerta RECHAZA un proceso que nombre una bandera de autoridad, "
                              "así que estas dos lecturas nunca ocurren en el mismo proceso"),
            "reads_outside_the_panel_by_name": tuple(sorted(lab_outside_the_panel)),
            "may_be_read_generically": tuple(sorted(generic)),
            "the_count_is_a_lower_bound": outside["what_this_is"],
        },
        "refused_for_this_profile": published["refuses_for_this_profile"],
        "the_prohibition": ("el mandato prohíbe contar como integración efectiva un observable que el núcleo "
                            "calcula y la aplicación no lee; esta lista es ese conjunto, medido"),
        "status": PROPOSED,
    }


# == 11 · el segundo hallazgo: el vigía de sustitución =========================================================
SUBSTITUTION_NONE = "NADA_QUE_SUSTITUIR_EL_NUCLEO_NO_PRODUCE_ESTA_CANTIDAD"
SUBSTITUTION_REFUSED = "NADA_QUE_SUSTITUIR_EL_NUCLEO_SE_NIEGA_PARA_ESTE_PERFIL"
SUBSTITUTION_RECORDED = "EL_NUMERO_ES_DEL_HEREDADO_Y_EL_REGISTRO_NOMBRA_LOS_DOS_MOTORES"
SUBSTITUTION_SILENT = "EL_NUMERO_ES_DEL_HEREDADO_Y_NADA_LO_DICE"
SUBSTITUTION_CORE = "EL_NUMERO_ES_DEL_NUCLEO_EN_UN_MINUTO_COMPROMETIDO"


@_preview.lineage_sensitive_cache(maxsize=1)
def substitution_watch() -> dict:
    """**¿Se sustituye en silencio un valor del núcleo por el del motor heredado?** Campo por campo, medido.

    La definición que se mide, y no una impresión: una celda es una sustitución **silenciosa** cuando la aplicación
    enseña, bajo el nombre clínico de una cantidad que el núcleo SÍ calcula para esta familia, el número del motor
    heredado, **y nada de lo que se ve ni de lo que queda registrado dice de qué motor viene**.

    Las tres piezas se miden por separado: que el núcleo la calcule (`who_computes`), que la aplicación enseñe un
    número (`what_the_user_sees`), y que algo lo diga —la marca de procedencia en la pantalla
    (`physiology_view.mark_mode`, apagada por omisión) o el registro de divergencias de la tabla certificada
    (`what_is_recorded`)—.
    """
    from candidate_lab import bedside
    computes, seen, recorded = who_computes(), what_the_user_sees(), what_is_recorded()
    rows: dict = {}
    for field in bedside.FIELDS:
        key = field.key
        shown = bool(seen[key]["in_the_decision_point_snapshot"]
                     or seen[key]["only_when_the_resident_asks_for_it"]
                     or seen[key]["in_the_state_but_not_in_the_snapshot"])
        engine = seen[key]["engine_of_the_number_shown"].get(key)
        has_record = bool(recorded[key]["named_in_the_certified_comparison_table"])
        if field.provenance == bedside.NOT_PRODUCED:
            verdict = SUBSTITUTION_NONE
        elif field.provenance == bedside.REFUSED_FOR_THIS_PROFILE:
            verdict = SUBSTITUTION_REFUSED
        elif field.provenance == bedside.ANOTHER_QUANTITY:
            # `TD-1004`: la rama que faltaba, y la pide la definición de arriba. Una sustitución exige «una cantidad
            # que el núcleo SÍ calcula»; esta clase declara exactamente lo contrario --el núcleo produce OTRA
            # cantidad, y el propio laboratorio dice que un ajuste de soporte no cuenta entre los observables que
            # gobierna--, así que aquí no hay nada que sustituir. Sin esta rama, `respiratory_support` caía al
            # último `elif` y salía como sustitución silenciosa con su propio
            # `the_core_computes_this_quantity` en `False`.
            verdict = SUBSTITUTION_NONE
        elif engine == "CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY":
            verdict = SUBSTITUTION_CORE
        elif shown and has_record:
            verdict = SUBSTITUTION_RECORDED
        elif shown:
            verdict = SUBSTITUTION_SILENT
        else:
            verdict = SUBSTITUTION_NONE
        rows[key] = {
            "verdict": verdict,
            "the_core_computes_this_quantity": computes[key]["verdict"] in ("LOS_DOS_MOTORES",
                                                                           "SOLO_EL_NUCLEO_COMUN"),
            "the_lab_class": field.provenance,
            "the_app_shows_a_number": shown,
            "the_engine_of_the_number_shown": engine,
            "the_screen_names_the_engine": seen[key]["the_provenance_mark_mode_by_default"] != "off",
            "the_record_names_both_engines": has_record,
            "named_in_the_certified_comparison_table": recorded[key][
                "named_in_the_certified_comparison_table"],
        }
    by_verdict: dict = {}
    for key, record in rows.items():
        by_verdict.setdefault(record["verdict"], []).append(key)
    run = live_run()["per_case"][CASES[0]]
    return {
        "per_field": rows,
        "the_record_only_covers_the_compared_minutes": {
            "core_minutes_in_the_measured_run": run["core_minutes"],
            "minutes_compared_against_the_legacy_engine": len(run["compared_minutes"]),
            "which": run["compared_minutes"],
            "what_it_means": ("la tabla certificada se aplica en los PUNTOS DE DECISIÓN, no en cada minuto: entre "
                             "dos decisiones los dos motores corren y su diferencia no queda escrita en ningún "
                             "registro de divergencia"),
        },
        "without_the_shadow": default_configuration_watch(),
        "by_verdict": {name: tuple(sorted(keys)) for name, keys in by_verdict.items()},
        "silent_substitutions": tuple(sorted(by_verdict.get(SUBSTITUTION_SILENT, ()))),
        "the_screen_never_names_the_engine": ("`physiology_view.mark_mode` y `physiology_view.mode` están en "
                                              "`off` por omisión, así que la marca de procedencia no viaja a "
                                              "ninguna pantalla aunque 11 lectores estén enrutados"),
        "what_saves_the_ten_covered_cells": ("no es la pantalla: es el REGISTRO. La tabla de comparación "
                                             "certificada nombra la cantidad y la sombra escribe un registro de "
                                             "divergencia con el valor de los dos motores cada vez que no "
                                             "coinciden en un minuto comparado"),
        "status": PROPOSED,
    }


@_preview.lineage_sensitive_cache(maxsize=1)
def default_configuration_watch() -> dict:
    """Lo mismo en la configuración POR OMISIÓN, que es la de producción: sin sombra el núcleo no corre.

    Se mide quitando del entorno toda bandera `MRS_` y abriendo un encuentro real: la sesión de sombra no se abre,
    el núcleo no calcula ningún minuto y no hay ningún registro de divergencia que nombrar. **No es una sustitución
    silenciosa**, porque no hay valor del núcleo que sustituir: es la ausencia del núcleo entera, que es una
    afirmación distinta y más fuerte.
    """
    import os
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    saved = {name: value for name, value in os.environ.items() if name.startswith("MRS_")}
    try:
        for name in saved:
            os.environ.pop(name, None)
        mode = rs.mode() if hasattr(rs, "mode") else None
        encounter = acceptance.Encounter(CASES[0])
        encounter.order("transfuse 2 units of packed red blood cells")
        shadow = getattr(encounter, "shadow", None)
        record = {
            "shadow_mode": mode,
            "the_shadow_session_opened": shadow is not None,
            "core_minutes": 0 if shadow is None else len(getattr(shadow, "minutes", ()) or ()),
            "divergence_records": 0 if shadow is None else sum(
                len(item.divergences or ()) for item in (getattr(shadow, "minutes", ()) or ())),
            "the_number_the_resident_sees": {name: encounter.state["observable"].get(name)
                                             for name in ("sbp", "dbp", "map", "hr", "respiratory_rate", "crt")},
        }
    finally:
        os.environ.update(saved)
    record["verdict"] = ("NO_HAY_VALOR_DEL_NUCLEO_QUE_SUSTITUIR" if not record["the_shadow_session_opened"]
                         else "LA_SOMBRA_SI_ABRE_EN_LA_CONFIGURACION_POR_OMISION")
    record["provenance"] = ("un encuentro real con el entorno limpiado de toda bandera `MRS_`; "
                           "`runtime_shadow.mode()` leído del mismo proceso")
    return record


# == 12 · las contradicciones entre fuentes, señaladas y no resueltas ==========================================
@_preview.lineage_sensitive_cache(maxsize=1)
def contradictions() -> tuple:
    """**Dónde dos fuentes del repositorio se contradicen.** Se señalan y se pide decisión: no se eligen aquí.

    La regla del proyecto es explícita: si dos fuentes se contradicen, señalar la contradicción y pedir decisión,
    sin elegir en silencio ni crear una tercera versión. Estas dos se miden, no se infieren.
    """
    import development_trajectory as dt
    from clinical_core import comparison
    run = live_run()["per_case"][CASES[0]]
    recorded = {str(item["variable"]) for item in run["divergences"]}
    table = {variable.name: bool(variable.legacy) for variable in comparison.VARIABLES}
    dt_legacy = {variable.key: variable.legacy for variable in dt.VARIABLES}
    found = []
    pairs = (("lactate", "lactate_mmol_l"), ("hb", "hb_g_dl"))
    disagreements = tuple((dt_key, core_key) for dt_key, core_key in pairs
                          if dt_legacy.get(dt_key) is None and table.get(core_key))
    if disagreements:
        found.append({
            "id": "P12-C1",
            "about": "si el motor heredado produce una hemoglobina y un lactato para esta familia",
            "source_a": ("`development_trajectory.VARIABLES`: declara `legacy = None` para `lactate` y para `hb`, "
                         "con el comentario «the key in the engine's observable, or None when the engine does not "
                         "show it»"),
            "source_b": ("`clinical_core.comparison.VARIABLES`: `lactate_mmol_l` y `hb_g_dl` tienen lector "
                         "heredado y son comparables, y `family_engine::_diagnostic` se los entrega al residente "
                         "cuando los pide"),
            "measured": ("en la corrida de `" + CASES[0] + "` la sombra escribió registros de divergencia para "
                         + ", ".join(f"`{name}`" for name in sorted(recorded & {"lactate_mmol_l", "hb_g_dl"}))
                         + ", de modo que el valor heredado existe y la comparación lo lee"),
            "consequence": ("las dos comprobaciones de dos motores de `development_trajectory` "
                            "—`check_one_source_for_each_variable` sobre `sbp/dbp/map` y "
                            "`check_cross_engine_divergence` sobre `hr`, `respiratory_rate`, `spo2`, `crt_s` y "
                            "`consciousness`— cubren 8 de las 12 variables de esa capa y dejan fuera el lactato "
                            "y la hemoglobina, que son dos de las tres cantidades del laboratorio que el núcleo "
                            "sí calcula"),
            "the_decision_asked_for": ("¿se amplía la tabla de `development_trajectory` a las doce variables que "
                                       "ella misma declara, usando el lector heredado que `clinical_core."
                                       "comparison` ya tiene, o se declara expresamente que esa capa sólo mide "
                                       "las ocho de la presentación del panel? No se elige aquí"),
            "it_is_not_resolved_here": True,
        })
    words = {}
    for name in ("comparison", "acs_reference", "legacy_adapter"):
        try:
            module = __import__(f"clinical_core.{name}", fromlist=[name])
        except Exception:
            continue
        mapping = getattr(module, "LEVEL_OF", None)
        if isinstance(mapping, dict):
            words[f"clinical_core/{name}.py::LEVEL_OF"] = dict(mapping)
    if words:
        found.append({
            "id": "P12-C2",
            "about": "si la correspondencia entre la palabra de la sala y el nivel entero del núcleo está declarada",
            "source_a": ("`candidate_lab.bedside`: «qué palabra corresponde a qué nivel es la decisión docente "
                         "`C-D4`, que sigue abierta, y el repositorio no la declara»; el laboratorio enseña el "
                         "nivel y no inventa la palabra"),
            "source_b": (f"`clinical_core/` la declara en {len(words)} sitios con la misma correspondencia: "
                         + "; ".join(f"{site} = {mapping}" for site, mapping in sorted(words.items()))),
            "measured": ("las tres tablas son idénticas y la de `comparison` es la que convierte la palabra "
                         "heredada en nivel para compararla con `consciousness_level` del núcleo, de modo que la "
                         "comparación certificada YA usa una correspondencia"),
            "consequence": ("`C-D4` está abierta para la PRESENTACIÓN y cerrada de hecho para la COMPARACIÓN. "
                            "Las dos afirmaciones conviven sin que ningún documento las ponga juntas"),
            "the_decision_asked_for": ("¿la correspondencia de `LEVEL_OF` es la respuesta a `C-D4` para la "
                                       "presentación, o es una convención de comparación que no autoriza a "
                                       "escribir la palabra? No se elige aquí"),
            "it_is_not_resolved_here": True,
        })
    return tuple(found)


@_preview.lineage_sensitive_cache(maxsize=1)
def the_authority_gate_today() -> dict:
    """**¿Puede la autoridad viva armarse hoy?** Se le pide la compuerta con todas sus banderas puestas y se anota.

    Es la medición que decide la primera cifra del mandato. La concesión nombra `sbp`, `dbp` y `map`, pero una
    concesión no abre la compuerta: la compuerta tiene diez condiciones y la del linaje exige que el núcleo activo
    sea un miembro **certificado**. No se deduce de ningún documento: se llama a `runtime_authority.gate`.

    No enciende nada: `gate` es una consulta y el entorno que se le pasa es un diccionario local que nunca llega a
    `os.environ`.
    """
    import runtime_authority as ra
    environ = {ra.AUTHORITY_FLAG: ra.MODE_LIMITED_COMMON_AUTHORITY,
               ra.SNAPSHOT_FLAG: "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1",
               ra.ENVIRONMENT_FLAG: "development",
               "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_PHASE3_SHADOW_FAMILIES": FAMILY,
               "MRS_OFFLINE_CASES": "1"}
    # Dos consultas: sin declarar acciones (la condición falla cerrado, que es correcto y es un artefacto de la
    # consulta) y declarando que ninguna acción no soportada ocurrió, que es lo que un encuentro real declararía.
    # Lo que queda fallando en la segunda es lo que de verdad cierra la compuerta.
    body = {}
    for label, unsupported in (("sin_declarar_acciones", None), ("declarando_ninguna_no_soportada", ())):
        result = ra.gate(None, environ=environ, case_id=CASES[0], family=FAMILY, unsupported=unsupported)
        body[label] = result.to_dict() if hasattr(result, "to_dict") else dict(vars(result))
    body, first = body["declarando_ninguna_no_soportada"], body["sin_declarar_acciones"]
    conditions = dict(body.get("conditions") or {})
    failing = tuple(sorted(name for name, value in conditions.items() if not value))
    granted = bool(body.get("granted"))
    # P15-01: la frase se DERIVA del veredicto. Antes afirmaba «sigue CERRADA por la condición del linaje, porque
    # el núcleo activo está en CANDIDATE», que dejó de ser cierto el día que la Enmienda 8 se certificó
    # técnicamente, y el generador siguió imprimiéndola con la lista de condiciones fallidas **vacía**.
    what = (("con las diez banderas puestas y declarando que ninguna acción no soportada ocurrió, las diez "
             "condiciones de la compuerta pasan y ninguna falla: la compuerta SE ABRIRÍA. Es un HIPOTÉTICO sobre un "
             "entorno construido aquí, no una medición de ningún encuentro: por omisión ninguna de esas banderas "
             "está puesta y la compuerta de este proceso no está abierta")
            if granted else
            ("con las diez banderas puestas y declarando que ninguna acción no soportada ocurrió, la compuerta "
             f"sigue CERRADA por {len(failing)} condición(es): `{'`, `'.join(failing)}`"))
    return {
        "granted": granted,
        "conditions": conditions,
        "failing_conditions": failing,
        "reasons": tuple(str(item) for item in (body.get("reasons") or ())),
        "without_declaring_actions_it_also_fails": tuple(
            sorted(name for name, value in dict(first.get("conditions") or {}).items() if not value)),
        "the_grant_names": tuple(__import__("runtime_authority").AUTHORITY_DOMAIN),
        # P15-01: lo que esta consulta es, dicho en el propio registro. Es la distinción que el apartado 33 del
        # mandato obliga a hacer: «si alguien pusiera las diez banderas» no es «hoy el residente ve».
        "it_is_a_hypothetical": True,
        "the_ten_flags_are_not_set_by_default": True,
        "what_it_means": what,
        "environment_passed_is_local": ("el diccionario se construye aquí y se pasa como argumento; `os.environ` "
                                        "no se toca y ninguna bandera queda encendida"),
        "provenance": "runtime_authority.gate(None, environ=<local>, case_id, family)",
        "status": PROPOSED,
    }


@_preview.lineage_sensitive_cache(maxsize=1)
def the_authority_gate_by_default() -> dict:
    """**¿Está abierta la compuerta en la configuración POR OMISIÓN?** Se le pregunta con un entorno **vacío**.

    Es la medición que la cifra honesta de la sala necesita, y no la hipotética: `the_authority_gate_today()`
    construye las diez banderas y pregunta «¿se abriría?»; esto pregunta «¿está abierta cuando nadie pone nada?».
    Determinista a propósito —el entorno es `{}`, no `os.environ`—, así que la cifra no depende de con qué
    variables se lance una prueba.
    """
    import runtime_authority as ra
    result = ra.gate(None, environ={}, case_id=CASES[0], family=FAMILY, unsupported=())
    body = result.to_dict() if hasattr(result, "to_dict") else dict(vars(result))
    conditions = dict(body.get("conditions") or {})
    return {"granted": bool(body.get("granted")),
            "failing_conditions": tuple(sorted(name for name, value in conditions.items() if not value)),
            "reasons": tuple(str(item) for item in (body.get("reasons") or ())),
            "environment_passed_is_empty": True,
            "provenance": "runtime_authority.gate(None, environ={}, case_id, family)",
            "status": PROPOSED}


# == 13 · las cifras agregadas que el mandato pide =============================================================
@_preview.lineage_sensitive_cache(maxsize=1)
def aggregate() -> dict:
    """**Las cifras de avance, sin optimizarlas.** Cada una dice qué cuenta y qué deja fuera.

    «Gobierna efectivamente» quiere decir: el núcleo lo calcula Y la aplicación lee ese número. No basta con que el
    núcleo lo calcule, y no basta con que haya un sitio donde escribirlo.
    """
    import runtime_authority as ra
    import runtime_shadow as rs
    from candidate_lab import bedside
    computes = who_computes()
    gate = the_authority_gate_today()
    by_default = the_authority_gate_by_default()
    moved = quantities_moved_by_each_order()
    seen = what_the_user_sees()
    not_read = computed_but_not_read()
    sustained = [field.key for field in bedside.FIELDS if field.provenance == bedside.FROM_THE_CORE]
    room = [key for key in bedside.FIELD_KEYS
            if seen[key]["engine_of_the_number_shown"].get(key) == "CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY"]
    reaching = [label for label, record in moved.items() if record["reaches_the_mechanism"]]
    acting = [label for label, record in moved.items()
              if record["reaches_the_mechanism"] and record["quantities_moved"]]
    not_mapped = [label for label, record in moved.items() if not record["reaches_the_mechanism"]]
    legacy = legacy_dependencies()
    retired = [key for key, record in legacy.items() if record["the_legacy_mechanism_was_retired"]]
    return {
        "observables_the_core_effectively_governs": {
            # P15-01: la cifra de la sala tiene **tres** valores y cada uno nombra su configuración. Un solo
            # número afirmaría una integración que no ocurrió, que es exactamente lo que el apartado 33 del
            # mandato prohíbe. `fraction` es el valor POR OMISIÓN --el que cualquiera ve hoy sin poner nada--
            # medido con la compuerta preguntada con un entorno vacío, no con el de este proceso.
            "in_the_resident_room": {
                "count": len(ra.AUTHORITY_DOMAIN) if by_default["granted"] else 0,
                "which": tuple(ra.AUTHORITY_DOMAIN) if by_default["granted"] else (),
                "of": len(bedside.FIELDS),
                "fraction": (f"{len(ra.AUTHORITY_DOMAIN)} / {len(bedside.FIELDS)}" if by_default["granted"]
                             else f"0 / {len(bedside.FIELDS)}"),
                "the_grant_names": tuple(ra.AUTHORITY_DOMAIN),
                "the_gate_is_open_by_default": by_default["granted"],
                "failing_gate_conditions_by_default": by_default["failing_conditions"],
                "but_the_gate_would_be_granted_with_the_ten_flags": gate["granted"],
                "failing_gate_conditions_with_the_ten_flags": gate["failing_conditions"],
                "by_configuration": {
                    "por_omision": {
                        "fraction": f"0 / {len(bedside.FIELDS)}" if not by_default["granted"]
                                    else f"{len(ra.AUTHORITY_DOMAIN)} / {len(bedside.FIELDS)}",
                        "what_it_is": ("sin ninguna bandera: el núcleo común no corre, la sesión no tiene sitio de "
                                       "autoridad y los 17 campos los calcula y los escribe el motor heredado"),
                        "the_gate_says": ("cerrada: " + "; ".join(by_default["reasons"])) if not by_default["granted"]
                                         else "abierta",
                    },
                    "desarrollo_autorizado_sin_la_capa_de_sustitucion": {
                        "fraction": (f"{len(ra.AUTHORITY_DOMAIN)} / {len(bedside.FIELDS)}" if gate["granted"]
                                     else f"0 / {len(bedside.FIELDS)}"),
                        "what_it_is": ("con las diez banderas: la autoridad comprometida reescribe la presión al "
                                       "cerrar cada turno, y el motor heredado la calculó y la escribió igual, una "
                                       "vez por minuto"),
                        "the_mandate_forbids_counting_it": ("apartado 33: «No contabilices como integración "
                                                            "fisiológica … Sobrescribir resultados del heredado»"),
                    },
                    "desarrollo_autorizado_con_la_capa_de_sustitucion": {
                        "fraction": (f"{len(ra.AUTHORITY_DOMAIN)} / {len(bedside.FIELDS)}" if gate["granted"]
                                     else f"0 / {len(bedside.FIELDS)}"),
                        "what_it_is": ("con `MRS_PHASE14_SUBSTITUTION` además: ninguna escritura heredada del "
                                       "dominio aterriza y el número del núcleo es el único que existe"),
                        "measured_in": "docs/PHASE15_EFFECTIVE_GOVERNANCE.md (encuentros reales, los dos casos)",
                    },
                },
                "why": (("por omisión la compuerta está cerrada: " + "; ".join(by_default["reasons"]))
                        if not by_default["granted"] else
                        "por omisión la compuerta está abierta, lo que esta medición no esperaba"),
                "and_only_in": "los minutos que la autoridad viva de desarrollo comprometa",
            },
            "in_the_faculty_lab": {
                "count": len(sustained), "which": tuple(sorted(sustained)),
                "of": len(bedside.FIELDS), "fraction": f"{len(sustained)} / {len(bedside.FIELDS)}",
                "and_only_in": "un proceso que cumple las cinco condiciones de `candidate_lab.decide`",
            },
            "the_two_are_not_the_same_set": ("la sala lleva `sbp`/`dbp`/`map`; el laboratorio lleva además la "
                                             "frecuencia cardíaca, la respiratoria, la saturación, el relleno, el "
                                             "lactato y la hemoglobina, y no lleva ninguna de las cuatro "
                                             "etiquetas ni la palabra de la consciencia"),
        },
        "patients_the_core_sustains_entirely": {
            "count": 0,
            "why": ("ninguno: en el mejor de los dos alcances quedan 8 de los 17 campos fuera del núcleo "
                    "—cuatro etiquetas que no produce, tres celdas del gas que se niega a producir para este "
                    "perfil y la palabra de la consciencia—, y la sala y el laboratorio no coexisten en un "
                    "proceso"),
            "cases_with_any_core_value_at_all": tuple(CASES),
            "cases_in_the_bank_with_a_registered_adapter": "15 (medido y publicado en la Fase 9; no se re-mide)",
        },
        "interventions_acting_on_a_real_mechanism": {
            "orders_probed": len(moved),
            "orders_that_reach_the_core_mechanism": tuple(sorted(reaching)),
            "orders_that_move_at_least_one_quantity": tuple(sorted(acting)),
            "orders_the_registered_adapter_does_not_represent": tuple(sorted(not_mapped)),
            "the_adapter_declares_it_maps": order_response()["the_adapter_declares_it_maps"],
            "limit": ("«actúa sobre un mecanismo real» se mide aquí sobre el NÚCLEO. Las dos que no mapea sí "
                      "actúan sobre el motor heredado, y la norepinefrina además sobre la autoridad viva por su "
                      "propia concesión, que no pasa por el adaptador"),
        },
        "remaining_legacy_dependencies": {
            "mechanisms_retired": len(retired),
            "of": len(legacy),
            "reader_sites_per_row": {key: legacy[key]["legacy_reader_sites_in_the_root_tree"]
                                     for key in legacy},
            "the_union_is_not_the_sum": ("un sitio que lee dos campos del mismo dominio se cuenta una vez por "
                                         "campo: las filas no se suman entre sí"),
        },
        "what_the_core_computes_and_nothing_reads": {
            "in_the_room": not_read[READ_BY_THE_ROOM]["how_many_not_read"],
            "in_the_lab": not_read[READ_BY_THE_FACULTY_LAB]["how_many_not_read"],
            "of": not_read["how_many"],
        },
        "readers_consuming_a_common_result_through_a_view": 0,
        "COMMON_CORE_RUNTIME_AUTHORITY": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        "not_optimised": ("el denominador es lo que el residente ve, no lo que el núcleo calcula: contar sobre el "
                          "núcleo daría un porcentaje más alto y mediría otra cosa"),
        "status": PROPOSED,
    }


# == 14 · la compuerta ========================================================================================
def problems() -> list:
    """Toda razón por la que esta medición no se puede leer. Vacío = se puede. Cada motivo basta por sí solo."""
    import runtime_shadow as rs
    out: list = []
    rows = the_rows()
    if sum(1 for row in rows if row["kind"] == FIELD_ROW) != 17:
        out.append("las filas de campo no son 17")
    if sum(1 for row in rows if row["kind"] == DOMAIN_ROW) != 9:
        out.append("las filas de dominio no son nueve")
    if len(COLUMNS) != 8:
        out.append("las columnas no son las ocho del mandato")
    if rs.COMMON_CORE_RUNTIME_AUTHORITY is not False:
        out.append("COMMON_CORE_RUNTIME_AUTHORITY no está en False")
    control = field_census()["control_pressure_domain"]
    if not control["they_agree"]:
        out.append(f"el control de fidelidad del censo no cuadra: {control}")
    # `TD-1004`: el control que impide que la lectura por CLASE y la medición por NOMBRE se separen en silencio.
    # Para toda fila de campo cuya clase dice que el núcleo produce la cantidad, alguna de sus claves tiene que
    # resolver a algo que una corrida publique; y una fila que se declara sustitución no puede decir a la vez que
    # el núcleo no calcula su cantidad.
    computes, watch = who_computes(), substitution_watch()
    for key, cell in computes.items():
        if _row(key)["kind"] != FIELD_ROW:
            continue
        if _core_produces_the_quantity(cell["core_class_in_the_lab"]) and not cell[
                "the_core_publishes_the_name_this_key_resolves_to"]:
            out.append(f"{key}: la clase dice que el núcleo produce la cantidad y ninguna corrida publica su clave")
    for key, record in watch["per_field"].items():
        if record["verdict"] == SUBSTITUTION_SILENT and not record["the_core_computes_this_quantity"]:
            out.append(f"{key}: se declara sustitución silenciosa y a la vez que el núcleo no calcula la cantidad")
    built = matrix()
    for entry in built["rows"]:
        for name in COLUMNS:
            cell = entry["cells"][name]
            if not isinstance(cell, dict) or not cell.get("provenance"):
                out.append(f"{entry['row']['key']} / {name}: la celda no nombra su procedencia")
    return out


def what_this_does_not_do() -> tuple:
    return (
        "no transfiere ninguna autoridad y no abre ninguna concesión",
        "no toca ninguna bandera: COMMON_CORE_RUNTIME_AUTHORITY sigue en False",
        "no elige ni calibra ningún parámetro y no escribe fisiología",
        "no cambia lo que ve el residente y no cablea ninguna pantalla",
        "no escribe en ningún almacén, no llama a ninguna IA y no toca la red",
        "no edita clinical_core/, el lector, family_engine.py, active_order_context.py, clinical_cases.py, "
        "validation/, los baselines, las instantáneas, las concesiones ni ningún registro sellado",
        "no resuelve ninguna contradicción clínica: las señala y pide decisión",
        "no inicia el piloto",
    )


# == 15 · el documento, que se GENERA ==========================================================================
#: Las abreviaturas de la tabla compacta. Cada una se define en el propio documento, no fuera de él.
_COMPUTES = {"LOS_DOS_MOTORES": "los dos", "SOLO_EL_NUCLEO_COMUN": "**sólo el núcleo**",
             "SOLO_EL_MOTOR_HEREDADO": "sólo el heredado", "NINGUNO_DE_LOS_DOS": "**ninguno**"}
_WRITES = {"AUTORIDAD_VIVA_DE_DESARROLLO_DE_PRESION_DE_GI": "autoridad GI (concedida)",
           "SOLO_EL_MOTOR_HEREDADO_HAY_SITIO_PERO_NO_CONCESION": "heredado · hay sitio, no hay concesión",
           "SOLO_EL_MOTOR_HEREDADO_Y_NO_HAY_SITIO_DONDE_ESCRIBIR": "heredado · **no hay sitio**"}


def _sees(cell: dict) -> str:
    parts = []
    if cell["in_the_decision_point_snapshot"]:
        parts.append("en la instantánea")
    if cell["only_when_the_resident_asks_for_it"]:
        parts.append("sólo si lo pide")
    if cell["in_the_state_but_not_in_the_snapshot"]:
        parts.append("en el estado, no en la instantánea")
    if cell["the_resident_never_sees_it"]:
        parts.append("**nunca**")
    return " · ".join(parts) or "—"


def _abridge(text: str, width: int = 68) -> str:
    """Una línea del mecanismo, abreviada **y marcada** como abreviada. El texto entero vive en `what_moves_it()`."""
    head = str(text).split(":")[0].split(";")[0].strip()
    return head if len(head) <= width else head[:width].rsplit(" ", 1)[0] + " …"


def _row_cells(entry: dict) -> list:
    cells, key = entry["cells"], entry["row"]["key"]
    computes, writes = cells["quien_lo_calcula"], cells["quien_tiene_autoridad_para_escribirlo"]
    reads, moves = cells["quien_lo_lee"], cells["que_mecanismos_lo_modifican"]
    recorded, legacy = cells["que_queda_registrado"], cells["que_dependencias_heredadas_persisten"]
    orders = moves["orders_that_actually_move_this_row_in_the_core"]
    reach = moves["orders_that_reach_the_core_mechanism"]
    return [
        f"`{key}`",
        _COMPUTES[computes["verdict"]] + (f" (`{'`, `'.join(computes['core_keys'])}`)"
                                          if computes["core_keys"] else ""),
        _WRITES[writes["who"]],
        f"{reads['census_sites']} sitios · {reads['census_modules']} módulos"
        + (" · lab sí" if reads["the_lab_reads_a_core_value_for"] else " · lab no"),
_abridge(moves["core_mechanism"]) if moves["core_mechanism"] else "**no existe**",
        (f"{len(orders)} de {len(reach)} mueven" if moves["core_quantities"] else "sin cantidad del núcleo"),
        _sees(cells["que_ve_el_usuario"]),
        ("tabla certificada: `" + "`, `".join(recorded["named_in_the_certified_comparison_table"]) + "`"
         if recorded["named_in_the_certified_comparison_table"] else "**ningún registro de los dos motores**"),
        f"{legacy['legacy_reader_sites_in_the_root_tree']} lectores · retirado: no",
    ]


_HEAD = ("fila", "1 quién lo calcula", "2 quién puede escribirlo", "3 quién lo lee", "4 qué mecanismo",
         "5 órdenes", "6 qué ve el usuario", "7 qué queda registrado", "8 deuda heredada")


def _table(rows: list) -> str:
    out = ["| " + " | ".join(_HEAD) + " |", "|" + "|".join(["---"] * len(_HEAD)) + "|"]
    out += ["| " + " | ".join(cells) + " |" for cells in rows]
    return "\n".join(out)


def render() -> str:
    """El documento publicado. **No editar a mano**: una prueba exige que sea exactamente esto."""
    import runtime_shadow as rs
    built = matrix()
    gate = the_authority_gate_today()
    totals = aggregate()
    not_read = computed_but_not_read()
    watch = substitution_watch()
    census = field_census()
    counted = the_labs_declared_fields()
    origin = provenance_of_the_arrival_numbers()
    response = order_response()
    moved = quantities_moved_by_each_order()
    room = totals["observables_the_core_effectively_governs"]["in_the_resident_room"]
    lab = totals["observables_the_core_effectively_governs"]["in_the_faculty_lab"]
    fields = [entry for entry in built["rows"] if entry["row"]["kind"] == FIELD_ROW]
    domains = [entry for entry in built["rows"] if entry["row"]["kind"] == DOMAIN_ROW]
    lines = [
        "# La matriz efectiva: los 17 campos del laboratorio y los nueve dominios de GI, por las ocho columnas "
        "del mandato",
        "",
        "**No editar a mano.** Este documento lo **genera** `test_phase12_gi_matrix_analysis.render()` y una "
        "prueba (`test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado`) exige "
        "que el archivo sea exactamente su salida. Regenerarlo:",
        "",
        "```",
        "python3.11 -c \"import pathlib, test_phase12_gi_matrix_analysis as m; "
        "pathlib.Path(m.DOCUMENT).write_text(m.render(), encoding='utf-8')\"",
        "```",
        "",
        "**Encargo que lo autoriza:** primera prioridad del mandato del 2026-12-30 — «Construye la matriz efectiva "
        "de los 17 campos del laboratorio y los nueve dominios fisiológicos de GI. Para cada uno, documenta y "
        "verifica: quién lo calcula, quién tiene autoridad para escribirlo, quién lo lee, qué mecanismos lo "
        "modifican, qué órdenes llegan al mecanismo, qué ve el usuario, qué queda registrado, qué dependencias "
        "heredadas persisten.»",
        "",
        "**Qué es.** Una **medición**, no fisiología y no migración. Cada celda sale de una lectura del código o de "
        "una corrida. **Ninguna decisión tomada**, ningún parámetro elegido, ninguna autoridad ampliada: "
        f"`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `{rs.COMMON_CORE_RUNTIME_AUTHORITY}`.",
        "",
        "**Qué NO es.** Las ocho columnas **no son** los ocho pasos del itinerario de la Fase 9: "
        + built["not_the_same_as_the_nine_steps"] + ".",
        "",
        "---",
        "",
        "## 0. Las cinco frases que esta medición cambia",
        "",
        # P15-01: la frase se genera **entera**. La versión anterior tenía cosido a mano «no 3 / 17», de modo que
        # cuando la cifra medida pasó a 3 / 17 el documento publicaba «la cifra honesta es 3 / 17, no 3 / 17», y la
        # condición que falta salía como cadena vacía porque daba por hecho que siempre quedaría alguna.
        f"1. **Por omisión —sin ninguna bandera— el residente no ve ningún número calculado por el núcleo común: "
        f"la cifra honesta de la sala es {room['fraction']}.** La concesión nombra "
        f"`{'`, `'.join(room['the_grant_names'])}`, y "
        + (f"desde que la Enmienda 8 se certificó técnicamente la compuerta de autoridad **sí se abriría** con las "
           f"diez banderas puestas: sus {len(gate['conditions'])} condiciones pasan y ninguna falla. Por eso la "
           f"cifra de la sala tiene **tres** valores y cada uno dice su configuración: **"
           + room["by_configuration"]["por_omision"]["fraction"] + " por omisión**, **"
           + room["by_configuration"]["desarrollo_autorizado_sin_la_capa_de_sustitucion"]["fraction"]
           + " sobrescritos** con la configuración de desarrollo autorizada sin la capa de sustitución —que el "
           "apartado 33 del mandato prohíbe contabilizar como integración fisiológica— y **"
           + room["by_configuration"]["desarrollo_autorizado_con_la_capa_de_sustitucion"]["fraction"]
           + " gobernados** con `MRS_PHASE14_SUBSTITUTION` puesta, medidos en encuentros reales en "
           "`docs/PHASE15_EFFECTIVE_GOVERNANCE.md`. «"
           + room["by_configuration"]["desarrollo_autorizado_con_la_capa_de_sustitucion"]["fraction"]
           + " gobernados» **a secas** afirmaría una integración que no ocurrió: ninguna de las diez banderas está "
           "puesta por omisión."
           if gate["granted"] else
           f"con las diez banderas puestas la compuerta de autoridad **sigue cerrada** por "
           f"{len(gate['failing_conditions'])} condición(es): `{'`, `'.join(gate['failing_conditions'])}`."),
        f"2. **El laboratorio docente sí lee nueve de los diecisiete** ({lab['fraction']}) —y "
        f"{counted['how_many_extra']} campos más del control de la fuente que el residente no ve, "
        f"{counted['what_the_lab_declares_in_total']} declarados en total—, y es el **único** "
        f"sitio de la aplicación donde un observable del núcleo se presenta. Los dos alcances **no coexisten en "
        f"un proceso**: la compuerta del laboratorio rechaza un proceso que nombre una bandera de autoridad.",
        f"3. **El núcleo publica {not_read['how_many']} cantidades por minuto para esta familia y la aplicación "
        f"lee {not_read[READ_BY_THE_FACULTY_LAB]['how_many']}.** Las otras "
        f"{not_read[READ_BY_THE_FACULTY_LAB]['how_many_not_read']} son las que el mandato prohíbe contar como "
        f"integración efectiva.",
        f"4. **No hay ninguna sustitución silenciosa entre los 17 campos**, y lo que lo impide **no es la "
        f"pantalla sino el registro**: la marca de procedencia está en `off` por omisión en las dos vistas, y lo "
        f"que nombra los dos motores es la tabla de comparación certificada. Con la sombra apagada —la "
        f"configuración por omisión— no hay registro **porque no hay núcleo**: "
        f"{watch['without_the_shadow']['core_minutes']} minutos calculados.",
        f"5. **{len(totals['interventions_acting_on_a_real_mechanism']['orders_that_move_at_least_one_quantity'])} "
        f"de las {totals['interventions_acting_on_a_real_mechanism']['orders_probed']} órdenes probadas llegan al "
        f"mecanismo del núcleo** y todas ellas mueven algo; la norepinefrina y la hemostasia endoscópica **no las "
        f"representa el adaptador registrado**.",
        "",
        "---",
        "",
        "## 1. Los campos, contados aquí y no copiados del mandato",
        "",
        f"El mandato nombra **17** y **17** son los de `candidate_lab.bedside.FIELDS`, que es el denominador de lo "
        f"que el residente ve. **No falta ninguno.** Pero desde P11-06 el laboratorio declara "
        f"**{counted['what_the_lab_declares_in_total']}**: los 17 más **{counted['how_many_extra']}** campos del "
        f"**control de la fuente** (`candidate_lab.source_effect.SOURCE_FIELDS`).",
        "",
        "| campo extra | unidades | canal del núcleo | clase |",
        "|---|---|---|---|",
    ] + [
        f"| `{field['key']}` | {field['units']} | `{field['core_key']}` | `{field['class']}` |"
        for field in counted["the_source_fields_the_resident_never_sees"]
    ] + [
        "",
        ("**Los cuatro vienen del núcleo y los cuatro son canales de estado**: ninguno viaja en la vista "
         "`Derived`. Y no entran en los 17 porque "
         if counted["they_are_all_from_the_core"] and counted["they_are_all_state_channels"]
         else "**Medido: no todos vienen del núcleo ni todos son canales de estado.** ")
        + counted["why_they_are_not_in_the_seventeen"] + ".",
        "",
        f"**Y el control de la fuente tiene cinco desenlaces, de los que el laboratorio puede enseñar uno**: "
        f"`{counted['the_only_one_the_lab_can_show']}` de "
        f"{len(counted['the_five_outcomes_of_source_control'])}. Los otros cuatro no tienen observable porque el "
        f"módulo de enfermedad del núcleo certificado lleva **una** cuota que sólo baja una vez. Es un límite "
        f"medido del mecanismo, no una omisión de la presentación.",
        "",
        "---",
        "",
        "## 2. Quién calcula el arribo · el patrón comprobado en la fuente",
        "",
        "Otra línea halló que `clinical_cases.py` **no menciona `pump_reserve` ni una vez** y que el 0,5 que varios "
        "documentos atribuyen a un caso de ACS describe una **referencia fija de la Fase 2**, no al paciente. Aquí "
        "se comprueba el mismo patrón en la hemorragia digestiva, leyendo la **fuente** y no lo que un documento "
        "afirme. Da dos hallazgos materiales.",
        "",
        f"**P12-H3 · De las {origin['how_many_anchor_fields']} anclas del arribo, sólo "
        f"{origin['how_many_tell_them_apart']} distinguen a los dos pacientes de GI, y son las que el residente ya "
        f"ve.** Las otras {origin['how_many_are_identical']} valen lo mismo en los dos porque son el neutro "
        f"declarado de `runtime_arrival_state.NEUTRAL` o están ausentes. "
        f"`clinical_cases.py` menciona `pump_reserve` **{origin['clinical_cases_mentions_pump_reserve']} veces**, y "
        f"el perfil del adaptador **no recibe el caso** (`profile{origin['the_profile_signature']}`), así que todo "
        f"lo que vive en el perfil es una referencia de la **familia** y no del paciente.",
        "",
        "Por las siete capas del arribo (`runtime_arrival_state.LAYERS`, de la decisión D0):",
        "",
        "| capa del arribo | qué significa | distinguen a los dos pacientes | en el neutro o ausentes |",
        "|---|---|---|---|",
    ] + [
        f"| `{name}` | {item['means']} | "
        + (", ".join(f"`{field}`" for field in item["fields_that_tell_the_patients_apart"]) or "**ninguna**")
        + " | " + (", ".join(f"`{field}`" for field in item["fields_at_the_neutral_or_absent"]) or "—") + " |"
        for name, item in origin["the_seven_layers_of_arrival"].items()
    ] + [
        "",
        "La capa 7 es, en las palabras del propio repositorio, «lo que hace que este paciente responda distinto de "
        "otro con el mismo insulto», y **ninguno** de sus tres campos distingue a los dos pacientes. Lo mismo la "
        "capa 1, el estado basal, y la capa 4, la deuda acumulada. Los dos pacientes de GI se diferencian **sólo** "
        "en los números que el residente puede leer al llegar; todo lo que los haría responder distinto al mismo "
        "tratamiento está en el neutro de la familia."
        + (" Y ninguno de los dos declara nada: `Anchors.declared` está vacío en los dos."
           if origin["neither_case_declares_anything"] else
           " Alguno de los dos sí declara algo en `Anchors.declared`.")
        + " Es la causa mecánica de la ausencia de severidad de llegada que la revisión preliminar de E4 ya había "
          "medido como **D0**, nombrada ahora en su fuente.",
        "",
        f"**P12-H4 · La familia de referencia no declara un mapeo de arribo certificado, y la ruta que sí usa "
        f"descarta tres anclas que el caso declara.** `gi_bleed in CERTIFIED_ARRIVAL_MAPPINGS` es "
        f"**{origin['gi_declares_a_certified_arrival_mapping']}**: el único miembro es "
        f"`{origin['the_certified_mappings_cover'][0]}`. El adaptador registrado construye sus anclas por "
        f"`{origin['the_live_route']}`, no por `anchors_from_truth`, y las dos rutas **no dan lo mismo**:",
        "",
        "| caso | ancla | ruta viva | ruta desde la verdad del caso |",
        "|---|---|---|---|",
    ] + [
        f"| `{case}` | `{item['field']}` | {item['live_route']} | {item['route_from_the_cases_own_truth']} |"
        for case, body in origin["what_the_live_route_drops"].items()
        for item in body.get("fields_the_two_routes_disagree_on", ())
        if item["field"] != "declared"
    ] + [
        "",
        "El caso declara `abg_hco3` y `abg_paco2` —"
        + "; ".join(f"`{case}`: {body['the_case_declares']['abg_hco3']} y "
                    f"{body['the_case_declares']['abg_paco2']}"
                    for case, body in origin["what_the_live_route_drops"].items()
                    if "the_case_declares" in body)
        + "— y la ruta viva los entrega como `None`. **No** se añadió `gi_bleed` a "
        "`CERTIFIED_ARRIVAL_MAPPINGS`: declarar un mapeo de arribo es una decisión metodológica, no un cableado, y "
        "este encargo mide.",
        "",
        f"**Y los dos hallazgos son independientes.** La negativa del gas no se levantaría entregando esas dos "
        f"anclas: es una cuestión del **perfil**. Medido sobre el perfil comprometido de la familia, sus tres "
        f"ganancias de ácido-base valen `None` "
        f"(`{'`, `'.join(origin['the_acid_base_gains_of_the_committed_profile'])}`), así que la negativa no "
        f"depende del arribo." if origin["the_refusal_is_a_profile_matter_not_an_anchor_one"] else
        "anclas: medido, alguna ganancia de ácido-base del perfil sí tiene valor, así que la causa es otra.",
        "",
        "---",
        "",
        "## 3. La matriz · los 17 campos que el residente ve",
        "",
        "Columna por columna: **1** quién produce el número (los dos motores, sólo uno, ninguno) con la cantidad "
        "del núcleo entre comillas; **2** quién puede escribirlo hoy y si existe un sitio donde un valor del "
        "núcleo pueda aterrizar; **3** los sitios de lectura del árbol de módulos raíz y si el laboratorio lee "
        "una cantidad del núcleo para él; **4** el mecanismo del núcleo, en una línea; **5** cuántas de las "
        "órdenes que llegan al mecanismo mueven de verdad esta fila; **6** por qué camino lo ve el residente; "
        "**7** si la tabla de comparación certificada lo nombra; **8** cuántos sitios heredados lo leen y si el "
        "mecanismo heredado se retiró.",
        "",
        _table([_row_cells(entry) for entry in fields]),
        "",
        "## 4. La matriz · los nueve dominios fisiológicos de GI",
        "",
        "Los nueve son los del punto 6 del mandato del 2026-12-29, en su orden literal, declarados y comprobados "
        "en `test_gi_domain_sequence_analysis.DOMAINS`. **No se renumeran y no se inventa la lista.** Las filas "
        "**no se suman entre sí**: un sitio que lee dos campos del mismo dominio se cuenta una vez por campo, y "
        "el control de la fuente y la recaída comparten `hemostasis_relief`.",
        "",
        _table([_row_cells(entry) for entry in domains]),
        "",
        "---",
        "",
        "## 5. Primer hallazgo · qué calcula el núcleo que la aplicación NO lee",
        "",
        f"El núcleo publica **{not_read['how_many']}** cantidades por minuto para esta familia, en tres sitios "
        f"distintos que no se suman a ciegas: **{len(not_read['derived_observables'])}** observables derivados "
        f"(la vista `Derived`), **{len(not_read['state_channels_scalar'])}** canales de estado escalares y "
        f"**{len(not_read['state_channels_structured'])}** campos de los registros estructurados (la auxiliar, el "
        f"libro de sangre y lo que cada módulo de enfermedad anota de sí mismo).",
        "",
        "| alcance | lee | no lee | de | sólo cuando |",
        "|---|---:|---:|---:|---|",
        f"| **la sala del residente** | **0** (la concesión nombra "
        f"{not_read[READ_BY_THE_ROOM]['how_many']}) | **{not_read['how_many']}** | {not_read['how_many']} | "
        f"la autoridad viva comprometiera ese minuto — y **hoy la compuerta no se abre** |",
        f"| **el laboratorio docente** | {not_read[READ_BY_THE_FACULTY_LAB]['how_many']} | "
        f"{not_read[READ_BY_THE_FACULTY_LAB]['how_many_not_read']} | {not_read['how_many']} | "
        f"las cinco condiciones de proceso de `candidate_lab.decide` se cumplen y la cuenta es docente |",
        "",
        "**Las que nadie lee, una por una** (cota superior: la cuenta de lecturas es una cota inferior, porque un "
        "nombre construido en tiempo de ejecución no se ve):",
        "",
        "\n".join(f"* `{name}`" for name in not_read[READ_BY_THE_FACULTY_LAB]["not_read"]),
        "",
        "**Y las que el laboratorio nombra por su grupo sin nombrarlas a ellas**, que por eso van en las dos "
        "listas y no se cuentan como leídas: "
        + ", ".join(f"`{name}`" for name in
                    not_read[READ_BY_THE_FACULTY_LAB]["may_be_read_generically"]) + ".",
        "",
        "**Lo que el núcleo se niega a calcular para este perfil**, que no es lo mismo que no leerlo: "
        f"`{not_read['refused_for_this_profile']['acid_base']}`.",
        "",
        "## 6. Segundo hallazgo · dónde se sustituye un valor del núcleo por el del heredado",
        "",
        "**La definición que se mide**, y no una impresión: una celda es una sustitución **silenciosa** cuando la "
        "aplicación enseña, bajo el nombre clínico de una cantidad que el núcleo **sí** calcula para esta "
        "familia, el número del motor heredado, **y nada de lo que se ve ni de lo que queda registrado dice de "
        "qué motor viene**. Las tres piezas se miden por separado.",
        "",
        "| veredicto | campos |",
        "|---|---|",
    ]
    for name, keys in sorted(watch["by_verdict"].items()):
        lines.append(f"| `{name}` | " + ", ".join(f"`{key}`" for key in keys) + " |")
    lines += [
        "",
        f"**Sustituciones silenciosas halladas: {len(watch['silent_substitutions'])}.** "
        + ("Ninguna." if not watch["silent_substitutions"]
           else ", ".join(f"`{key}`" for key in watch["silent_substitutions"])),
        "",
        "**Pero lo que lo impide no es la pantalla.** " + watch["the_screen_never_names_the_engine"] + ". "
        + watch["what_saves_the_ten_covered_cells"] + ".",
        "",
        "**Y el registro sólo cubre los puntos de decisión.** En la corrida medida el núcleo calculó "
        f"**{watch['the_record_only_covers_the_compared_minutes']['core_minutes_in_the_measured_run']}** minutos y "
        f"se compararon **"
        f"{watch['the_record_only_covers_the_compared_minutes']['minutes_compared_against_the_legacy_engine']}**: "
        + watch["the_record_only_covers_the_compared_minutes"]["what_it_means"] + ".",
        "",
        "**En la configuración por omisión no hay nada que sustituir.** Con el entorno limpio de toda bandera "
        f"`MRS_`, `runtime_shadow.mode()` vale `{watch['without_the_shadow']['shadow_mode']}`, la sesión de sombra "
        f"**no se abre** y el núcleo calcula "
        f"**{watch['without_the_shadow']['core_minutes']}** minutos: el residente ve el motor heredado entero y "
        "ninguna afirmación dice otra cosa. Es una afirmación **más fuerte** que «no hay sustitución»: es la "
        "ausencia del núcleo.",
        "",
        "## 7. Las órdenes, medidas contra el mecanismo",
        "",
        f"Siete sondas —seis órdenes y la corrida sin ninguna, que es el control— sobre `{CASES[0]}` y "
        f"`{CASES[1]}`, {response['minutes']} minutos, la orden en el minuto "
        f"{response['order_minute']}, con el adaptador registrado "
        f"(`{response['adapter']}`, declara mapear `{'`, `'.join(response['the_adapter_declares_it_maps'])}`) y "
        "su perfil comprometido. Se compara el estado final con la orden y sin ella.",
        "",
        "| orden | ¿llega al mecanismo? | cantidades que mueve |",
        "|---|:-:|---|",
    ]
    for label, record in sorted(moved.items()):
        reach = "sí" if record["reaches_the_mechanism"] else "**no (hueco de mapeo)**"
        which = ", ".join(f"`{name}`" for name in record["quantities_moved"]) or "—"
        lines.append(f"| `{label}` | {reach} | {which} |")
    lines += [
        "",
        "**El límite de esta cuenta:** "
        + totals["interventions_acting_on_a_real_mechanism"]["limit"] + ".",
        "",
        "## 8. Las cifras de avance, sin optimizarlas",
        "",
        "| indicador del mandato | cifra | qué cuenta y qué deja fuera |",
        "|---|---|---|",
        # P15-01: la celda dice la configuración de la cifra. Antes afirmaba «no está concedida hoy» y pegaba una
        # lista de condiciones fallidas que desde la certificación de la Enmienda 8 está vacía.
        f"| observables que el núcleo gobierna efectivamente · **sala**, por omisión | **{room['fraction']}** | "
        + ("por omisión ninguna de las diez banderas está puesta y la compuerta está cerrada: "
           f"`{'`, `'.join(room['failing_gate_conditions_by_default'])}`"
           if not room["the_gate_is_open_by_default"] else "la compuerta está abierta por omisión")
        + " |",
        f"| la misma cifra · **con las diez banderas y sin la capa de sustitución** | "
        f"**{room['by_configuration']['desarrollo_autorizado_sin_la_capa_de_sustitucion']['fraction']}** | "
        "**sobrescritos, no sustituidos**: el apartado 33 del mandato prohíbe contabilizarlo como integración "
        "fisiológica |",
        f"| la misma cifra · **con la capa de sustitución** | "
        f"**{room['by_configuration']['desarrollo_autorizado_con_la_capa_de_sustitucion']['fraction']}** | "
        "ninguna escritura heredada del dominio aterriza; medido en encuentros reales en "
        "`docs/PHASE15_EFFECTIVE_GOVERNANCE.md` |",
        f"| observables que el núcleo gobierna efectivamente · **laboratorio** | **{lab['fraction']}** | "
        f"{lab['and_only_in']} |",
        f"| pacientes sostenidos íntegramente por el núcleo | **{totals['patients_the_core_sustains_entirely']['count']}** | "
        + totals["patients_the_core_sustains_entirely"]["why"] + " |",
        f"| intervenciones que actúan sobre un mecanismo real | "
        f"**{len(totals['interventions_acting_on_a_real_mechanism']['orders_that_move_at_least_one_quantity'])} de "
        f"{totals['interventions_acting_on_a_real_mechanism']['orders_probed']}** | "
        "medido sobre el NÚCLEO; las dos que no mapea sí actúan sobre el motor heredado |",
        f"| lectores que consumen un resultado del núcleo por una vista | "
        f"**{totals['readers_consuming_a_common_result_through_a_view']}** | "
        "`COMMON_VIEW_READERS` está vacío en las tres vistas publicadas |",
        f"| mecanismos heredados retirados | "
        f"**{totals['remaining_legacy_dependencies']['mechanisms_retired']} de "
        f"{totals['remaining_legacy_dependencies']['of']}** | "
        "donde hay autoridad, ésta escribe ENCIMA del refresco del motor y no lo sustituye |",
        f"| cantidades del núcleo que nada lee | "
        f"**{totals['what_the_core_computes_and_nothing_reads']['in_the_lab']} de "
        f"{totals['what_the_core_computes_and_nothing_reads']['of']}** | "
        "en el alcance más favorable, el del laboratorio docente |",
        "",
        "**El denominador se dice:** " + totals["not_optimised"] + ".",
        "",
        "## 9. Las contradicciones entre fuentes, señaladas y NO resueltas",
        "",
        "La regla del proyecto es explícita: si dos fuentes se contradicen, se señala la contradicción y se pide "
        "decisión, sin elegir en silencio ni crear una tercera versión.",
        "",
    ]
    for item in contradictions():
        lines += [
            f"### {item['id']} · {item['about']}",
            "",
            f"* **Fuente A.** {item['source_a']}.",
            f"* **Fuente B.** {item['source_b']}.",
            f"* **Medido.** {item['measured'][0].upper() + item['measured'][1:]}.",
            f"* **Consecuencia.** {item['consequence'][0].upper() + item['consequence'][1:]}.",
            f"* **La decisión que se pide.** {item['the_decision_asked_for'][0].upper()}"
            f"{item['the_decision_asked_for'][1:]}.",
            "",
        ]
    lines += [
        "## 10. Los límites de esta medición",
        "",
        "* el censo de lectores recorre los **módulos raíz** de la aplicación sin prefijo `test_`, no los "
        f"paquetes: `candidate_lab/`, `perfusion_view/` y `physiology_view/` **no entran** en esas cifras "
        f"({census['modules_walked']} módulos recorridos). Es la misma máquina publicada y no se cambió;",
        "* el control de fidelidad del censo cuadra exactamente: el dominio de presión da "
        f"{census['control_pressure_domain']['sites_measured_in_one_pass']} sitios y "
        f"{census['control_pressure_domain']['reads_in_one_pass']} lecturas tanto en una pasada como sumando sus "
        "tres campos;",
        "* «qué ve el usuario» se mide sobre **un** encuentro por caso, con los laboratorios pedidos de verdad. "
        "Un camino de la página que ese encuentro no recorra no aparece;",
        "* lo que el laboratorio lee de los canales se mide **por el nombre de la hoja** en sus fuentes: es una "
        "cota inferior de lo leído y, por tanto, una cota superior de lo no leído;",
        "* esta capa **no mide** coherencia clínica, no juzga ninguna trayectoria y no sustituye ninguna revisión "
        "docente.",
        "",
        "## 11. Lo que esta capa no hace",
        "",
    ]
    lines += [f"* {item}." for item in what_this_does_not_do()]
    lines += ["", f"**Estado:** `{PROPOSED}`.", ""]
    return "\n".join(lines)
