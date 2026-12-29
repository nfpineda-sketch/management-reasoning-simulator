"""FD-P9-01: la hemorragia digestiva como primera familia sostenida íntegramente por el núcleo común, medida.

*[2026-12-29, punto 6 del mandato: «Trabaja hacia la **hemorragia digestiva como primera familia sostenida
integralmente por el núcleo común**. Construye una secuencia de transferencia que incluya: presión arterial ·
perfusión y relleno capilar · frecuencia cardíaca · volumen y hemoglobina · lactato · respiración y equilibrio
ácido-base · consciencia · control definitivo de la fuente · deterioro, recuperación y recaída. **Para cada dominio,
completa el itinerario hasta su transferencia efectiva o deja identificado el impedimento concreto.** Prepara un
**paquete docente único de trayectorias representativas** … **en lugar de revisarlas una por una durante el
desarrollo.**» Y del punto 1, los indicadores: pacientes sostenidos íntegramente por el núcleo · dominios con
autoridad efectiva · mecanismos heredados sustituidos y retirados · lectores que consumen resultados del núcleo ·
dependencias restantes del motor heredado, con el límite «**No optimices artificialmente los porcentajes de
integración.**»]*

QUÉ ES ESTA CAPA. **Medición y arquitectura, no fisiología.** Dice, con números, dónde está cada uno de los nueve
dominios del punto 6 y qué lo bloquea exactamente. No escribe fisiología, no elige ningún parámetro y no transfiere
nada.

QUÉ REUTILIZA, SIN REHACERLO.

* el **criterio de transferibilidad** de `test_observable_transfer_analysis.per_observable()` (arribo exacto en los
  15 casos con adaptador, peor salto, y si el movimiento es el mecanismo de la propia enfermedad), con su control:
  tiene que elegir también a la presión;
* la **máquina de censo** de `test_integration_cost_analysis.classification()`, con el dominio cambiado y con la
  presión recorrida de nuevo como control de fidelidad;
* la **medición de alcanzabilidad** de `test_shadow_core_isolation._reachable()`, sin cambiarla;
* los **hallazgos cerrados** que no se vuelven a medir, enumerados en `CLOSED_AND_NOT_REMEASURED`.

QUÉ AÑADE. Tres cosas que ninguna capa anterior medía:

1. el criterio **restringido a la familia**: un dominio puede fallar el arribo en el banco y acertarlo en los dos
   casos de GI, y para «GI como primera familia» lo que decide es lo segundo (se publican los dos);
2. los **tres dominios que el criterio publicado no cubría** porque no están en la vista `Derived`: la hemoglobina,
   el equilibrio ácido-base (PaCO2 y pH) y el control de la fuente;
3. **dónde vive el candidato de cada dominio y si el tiempo de ejecución lo alcanza**, que es lo que convierte
   «implementado» en «implementado donde algo puede leerlo».

QUÉ NO HACE. No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no elige ni calibra ningún parámetro, no cambia lo que ve el
residente, no escribe en ningún almacén, no llama a ninguna IA, no toca la red y no inicia el piloto. No edita
`clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, `app.py`, `perfusion_view/`, las
concesiones, las instantáneas ni ningún registro sellado.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_integration_cost_analysis.py` y
`test_observable_transfer_analysis.py`: las guardas que cuentan los módulos raíz de la aplicación excluyen ese
prefijo y un registro sellado fija ese número (370).
"""
from __future__ import annotations

import functools

#: Lo que este análisis es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = "PROPOSED_SEQUENCE_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_SCREEN_CHANGED_NO_PARAMETER_CHOSEN"
#: La familia de este encargo, y sus dos casos del banco. No hay un tercero.
FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
MINUTES = 60
#: El horizonte largo, para los dominios cuyo mecanismo heredado sólo se mueve con el tiempo (la recuperación
#: heredada tiene una constante de 45 minutos y un retardo de 30).
LONG_MINUTES = 120

#: Lo que NO se vuelve a medir porque ya está cerrado y publicado.
CLOSED_AND_NOT_REMEASURED = (
    "la frecuencia cardíaca de llegada no es promovible por declaración en el banco entero: de 2 501 combinaciones "
    "barridas, 0 alcanzan la observada y el supremo queda 11,5 /min por debajo (`TD-594`, `TD-603`); lo que esta "
    "capa añade es que en LOS DOS CASOS DE GI el arribo sí sale exacto, que es otra pregunta",
    "la presión de GI es coherente y no se reabre (`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md`)",
    "los cinco lectores del relleno que un encuentro ejecuta están todos sellados (`TD-649`): se reutiliza, no se "
    "vuelve a perfilar sólo para el relleno",
    "C-D3 (la saturación) quedó RESUELTO_EFECTIVAMENTE: la SpO2 no se toca y no es uno de los nueve dominios",
)

#: **De dónde vienen los redondeos.** Cada uno se copia del motor de familias heredado o del laboratorio heredado,
#: que son los que hoy deciden lo que el residente ve. No son magnitudes del núcleo, no se eligieron aquí y no están
#: validadas clínicamente. Se copian para una sola cosa: poder preguntar «¿cambia el número que el residente ve?» en
#: vez de «¿cambia el número interno?», que es la pregunta equivocada.
DISPLAY_ROUNDING = {
    "sbp": (0, "family_engine._surface: int(round(...))"),
    "dbp": (0, "family_engine._surface: int(round(...))"),
    "map": (0, "app.py::_vitals_cells imprime la PAM entera"),
    "hr": (0, "family_engine._surface: int(round(...))"),
    "respiratory_rate": (0, "family_engine._surface: int(round(_clamp(rr, 3, 45)))"),
    "crt": (1, "family_engine._surface: round(crt, 1)"),
    "lactate_mmol_l": (1, "family_engine: round(max(.8, f['lactate'] + (f['circulation'] - 1) * 2), 1)"),
    "hemoglobin_g_dl": (1, "family_engine: round(f['hemoglobin'], 1)"),
    "pco2_mm_hg": (0, "family_engine: round(pco2)"),
    "ph": (2, "family_engine: round(6.1 + log10(...), 2)"),
}


#: Cómo llama la aplicación a cada cantidad del núcleo, **para redondear**. Es la tabla publicada
#: `test_observable_transfer_analysis.APP_NAME_OF` con sus dos huecos tapados y declarados: allí `lactate` vale
#: `None` (la tabla sólo cubre las celdas de constantes, y el lactato es un resultado de laboratorio) y
#: `monitor_rate_bpm` no aparece. **La tabla publicada no se modifica**: se completa aquí, donde hacen falta los
#: nombres de laboratorio, y la diferencia se declara en vez de quedar como un redondeo que no ocurre.
APP_FIELD_OF = {"lactate": "lactate_mmol_l", "monitor_rate_bpm": "hr", "blood_haemoglobin": "hemoglobin_g_dl"}


def _app_field(core_field: str) -> str:
    """El campo de la aplicación con cuyo redondeo se compara esta cantidad del núcleo."""
    import test_observable_transfer_analysis as published
    return APP_FIELD_OF.get(core_field) or published.APP_NAME_OF.get(core_field) or core_field


def _round_as_shown(field: str, value):
    """El valor como la pantalla lo muestra. Un dominio categórico no se redondea: se compara tal cual."""
    if value is None or field not in DISPLAY_ROUNDING:
        return value
    digits = DISPLAY_ROUNDING[field][0]
    return int(round(float(value))) if digits == 0 else round(float(value), digits)


# == 1 · los nueve dominios del punto 6, declarados en el orden del mandato =====================================
#: Cada dominio: cómo lo nombra el mandato, qué campos ve el residente, qué calcula el núcleo y dónde, qué lo
#: escribe hoy, y dónde vive el candidato cuando el núcleo no lo publica. **Nada de esto se mide: se declara y
#: luego se comprueba**, que es el orden correcto para que una declaración falsa aparezca como una falla.
DOMAINS = {
    "arterial_pressure": {
        "mandate_name": "presión arterial",
        "app_fields": ("sbp", "dbp", "map"),
        "core_fields": ("sbp", "dbp", "map"),
        "core_where": "clinical_core.derived.Derived.sbp / .dbp / .map",
        "legacy_site": "family_engine.py::_surface",
        "candidate_layer": None,
        "transferred_today": True,
    },
    "perfusion_and_capillary_refill": {
        "mandate_name": "perfusión y relleno capilar",
        "app_fields": ("crt", "peripheral_perfusion", "extremities"),
        "core_fields": ("crt_s",),
        "core_where": "clinical_core.derived.Derived.crt_s",
        "legacy_site": "family_engine.py::_surface",
        "candidate_layer": "perfusion_view",
        "transferred_today": False,
    },
    "heart_rate": {
        "mandate_name": "frecuencia cardíaca",
        "app_fields": ("hr",),
        "core_fields": ("pulse_rate_bpm", "monitor_rate_bpm"),
        "core_where": "clinical_core.derived.Derived.pulse_rate_bpm / .monitor_rate_bpm",
        "legacy_site": "family_engine.py::_surface",
        "candidate_layer": None,
        "transferred_today": False,
    },
    "volume_and_haemoglobin": {
        "mandate_name": "volumen y hemoglobina",
        "app_fields": ("hemoglobin_g_dl",),
        "core_fields": (),
        "core_where": "clinical_core.derived.blood_haemoglobin(state.blood, anchors, profile) y `CoreState.hb`; "
                      "NO está en la vista `Derived`",
        "legacy_site": "family_engine.py::_diagnostic_result (f['hemoglobin'])",
        "candidate_layer": "phase6_mechanisms.intravascular_balance",
        "transferred_today": False,
    },
    "lactate": {
        "mandate_name": "lactato",
        "app_fields": ("lactate_mmol_l",),
        "core_fields": ("lactate",),
        "core_where": "clinical_core.derived.Derived.lactate",
        "legacy_site": "family_engine.py::_diagnostic_result (f['lactate'] + (circulation - 1) * 2)",
        "candidate_layer": "phase6_mechanisms.lactate",
        "transferred_today": False,
    },
    "respiration_and_acid_base": {
        "mandate_name": "respiración y equilibrio ácido-base",
        "app_fields": ("respiratory_rate", "pco2_mm_hg", "ph", "bicarbonate_mmol_l"),
        "core_fields": ("respiratory_rate",),
        "core_where": "clinical_core.derived.Derived.respiratory_rate y `clinical_core.derived.respiration()` "
                      "(diez cantidades, de las que PaCO2 y pH son las dos que la vista `Derived` no lleva)",
        "legacy_site": "family_engine.py::_surface (la frecuencia) y family_engine.py::_diagnostic_result (el gas)",
        "candidate_layer": "runtime_respiratory_view",
        "transferred_today": False,
    },
    "consciousness": {
        "mandate_name": "consciencia",
        "app_fields": ("mental_status",),
        "core_fields": ("consciousness_level",),
        "core_where": "clinical_core.derived.Derived.consciousness_level",
        "legacy_site": "family_engine.py::_surface (escalera de presión) y family_engine.py::_mental_after_recovery",
        "candidate_layer": "phase6_mechanisms.consciousness",
        "transferred_today": False,
    },
    "definitive_source_control": {
        "mandate_name": "control definitivo de la fuente",
        "app_fields": ("endoscopy_at", "hemostasis_relief"),
        "core_fields": (),
        "core_where": "ninguna cantidad de la vista `Derived`: el control de la fuente no es un observable sino un "
                      "suceso que cambia el escritor de la hemorragia",
        "legacy_site": "family_engine.py::_endoscopy_minute",
        "candidate_layer": "phase6_mechanisms.obstructed_source",
        "transferred_today": False,
    },
    "deterioration_recovery_relapse": {
        "mandate_name": "deterioro, recuperación y recaída",
        "app_fields": ("perfusion_recovered_min", "hemostasis_relief"),
        "core_fields": (),
        "core_where": "ninguna: el deterioro es la integración misma, y la recuperación y la recaída NO están "
                      "implementadas (`docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md`)",
        "legacy_site": "family_engine.py::_mental_after_recovery (MENTAL_RECOVERY) y family_engine.py::_advance "
                       "(hemostasis_relief con recovery_tau_min 45)",
        "candidate_layer": "phase6_mechanisms.consciousness_recovery",
        "transferred_today": False,
    },
}
#: Los nueve, en el orden literal del punto 6. Que sean nueve y en ese orden lo comprueba una prueba.
THE_NINE = tuple(DOMAINS)


def _adapter():
    import runtime_shadow_families as fam
    return fam.ADAPTERS[FAMILY]


def _run(case: str, minutes: int = MINUTES):
    """El núcleo de la familia, con su adaptador REGISTRADO y su perfil comprometido. No con una configuración de
    estudio: lo que se mide es lo que el tiempo de ejecución tendría delante, no lo que un arnés puede armar."""
    import clinical_core.integration as integration
    adapter = _adapter()
    anchors = adapter.anchors(case, "midpoint")
    profile = adapter.profile("midpoint")
    writers = list(adapter.writers(case, "midpoint"))
    return anchors, profile, integration.run(anchors, writers, minutes, profile).states


# == 2 · paso 2 · qué calcula de verdad el núcleo PARA ESTA FAMILIA ============================================
@functools.lru_cache(maxsize=1)
def core_computability() -> dict:
    """**¿El núcleo produce este dominio para la hemorragia digestiva, con el adaptador registrado?**

    No es la misma pregunta que «¿el núcleo tiene el mecanismo?». Un mecanismo que el perfil de la familia no
    declara **se niega**, y negarse es lo que esta función mide: se invoca y se anota lo que pasa.
    """
    import clinical_core.derived as dv
    out = {}
    for case in CASES:
        anchors, profile, states = _run(case)
        published = dv.derive(states[0], anchors, profile).to_dict()
        rows = {}
        for name, domain in DOMAINS.items():
            fields = {field: published.get(field) for field in domain["core_fields"]}
            rows[name] = {"published_in_Derived": tuple(sorted(f for f, v in fields.items() if v is not None)),
                          "missing_from_Derived": tuple(sorted(f for f in domain["core_fields"]
                                                               if published.get(f) is None))}
        # Las tres cantidades que la vista `Derived` NO lleva, invocadas una por una.
        try:
            rows["volume_and_haemoglobin"]["computed_outside_Derived"] = {
                "blood_haemoglobin": round(float(dv.blood_haemoglobin(states[0].blood, anchors, profile)), 4),
                "at_minute_60": round(float(dv.blood_haemoglobin(states[-1].blood, anchors, profile)), 4),
                "state_hb": round(float(states[0].hb), 4)}
            rows["volume_and_haemoglobin"]["computes"] = True
        except Exception as error:                                     # noqa: BLE001 - lo dice la fila
            rows["volume_and_haemoglobin"]["computes"] = False
            rows["volume_and_haemoglobin"]["refusal"] = f"{type(error).__name__}: {error}"
        try:
            breath = dv.respiration(states[0], anchors, profile)
            rows["respiration_and_acid_base"]["computed_outside_Derived"] = {
                "paco2": round(float(breath.paco2), 3), "ph": round(float(breath.ph), 4)}
            rows["respiration_and_acid_base"]["computes"] = True
        except Exception as error:                                     # noqa: BLE001 - es el hallazgo
            rows["respiration_and_acid_base"]["computes"] = False
            rows["respiration_and_acid_base"]["refusal"] = f"{type(error).__name__}: {error}"
            rows["respiration_and_acid_base"]["the_profile_declares"] = {
                "acid_base_active": dv.acid_base_active(profile),
                "respiratory_mechanics_active": dv.respiratory_mechanics_active(profile)}
        for name in THE_NINE:
            if "computes" not in rows[name]:
                rows[name]["computes"] = bool(rows[name]["published_in_Derived"]) or bool(DOMAINS[name]["core_fields"])
        # El control de la fuente y la recuperación no son cantidades: se preguntan por su mecanismo, no por su campo.
        rows["definitive_source_control"]["computes"] = False
        rows["definitive_source_control"]["refusal"] = (
            "el núcleo certificado no tiene un mecanismo de control de la fuente: el escritor de la hemorragia "
            "sangra a una tasa y nada la detiene; los cinco desenlaces viven en "
            "`phase6_mechanisms.obstructed_source`, fuera del núcleo y fuera del alcance del tiempo de ejecución")
        rows["deterioration_recovery_relapse"]["computes"] = False
        rows["deterioration_recovery_relapse"]["refusal"] = (
            "el deterioro SÍ (es la integración misma); la recuperación y la recaída NO: una carga reversible "
            "necesitaría una constante de tiempo que el núcleo no declara, y el piso de llegada de la consciencia "
            "es irreversible (`docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md`)")
        out[case] = rows
    out["what_this_measures"] = ("se invoca el núcleo con el adaptador REGISTRADO y su perfil comprometido; una "
                                "negativa se anota con su excepción, no se interpreta")
    return out


# == 3 · paso 3 · las condiciones iniciales, como la pantalla las muestra ======================================
@functools.lru_cache(maxsize=1)
def arrival_in_gi() -> dict:
    """**¿El arribo del núcleo es el que el caso declara, redondeado como la pantalla lo muestra?**

    La diferencia con el criterio publicado es deliberada: allí el umbral era una tolerancia declarada (0,1 s);
    aquí la pregunta es si **el número que el residente ve** cambia, y para eso se aplica a los dos valores el
    mismo redondeo que el motor heredado aplica. El redondeo se copia de él y su procedencia va declarada.
    """
    import clinical_core.derived as dv
    import test_observable_transfer_analysis as published
    out = {}
    for case in CASES:
        anchors, profile, states = _run(case)
        derived = dv.derive(states[0], anchors, profile).to_dict()
        rows = {}
        for name, domain in DOMAINS.items():
            per_field = {}
            for core_field in domain["core_fields"]:
                anchor_name = published.ARRIVAL_ANCHOR.get(core_field)
                app_field = _app_field(core_field)
                declared = None if anchor_name is None else getattr(anchors, anchor_name, None)
                value = derived.get(core_field)
                if declared is None or value is None:
                    per_field[core_field] = {"declared_by_the_case": None, "core": value, "comparable": False}
                    continue
                shown_declared = _round_as_shown(app_field, declared)
                shown_core = _round_as_shown(app_field, value)
                per_field[core_field] = {
                    "declared_by_the_case": round(float(declared), 4), "core": round(float(value), 4),
                    "raw_jump": round(float(value) - float(declared), 4),
                    "as_the_screen_shows_them": (shown_declared, shown_core),
                    "the_screen_would_show_the_same_number": shown_declared == shown_core,
                    "comparable": True}
            comparable = [row for row in per_field.values() if row["comparable"]]
            rows[name] = {"per_core_field": per_field,
                          "fields_comparable": len(comparable),
                          "fields_the_screen_shows_identically": sum(
                              1 for row in comparable if row["the_screen_would_show_the_same_number"]),
                          "arrival_is_exact": (None if not comparable else all(
                              row["the_screen_would_show_the_same_number"] for row in comparable))}
        # Las dos cantidades que el núcleo calcula FUERA de la vista `Derived`: se preguntan por su propia puerta,
        # porque un dominio no deja de tener condiciones iniciales por no estar publicado.
        hb_declared, hb_core = float(anchors.hb), float(dv.blood_haemoglobin(states[0].blood, anchors, profile))
        rows["volume_and_haemoglobin"]["per_core_field"]["blood_haemoglobin"] = {
            "declared_by_the_case": round(hb_declared, 4), "core": round(hb_core, 4),
            "raw_jump": round(hb_core - hb_declared, 4),
            "as_the_screen_shows_them": (_round_as_shown("hemoglobin_g_dl", hb_declared),
                                         _round_as_shown("hemoglobin_g_dl", hb_core)),
            "the_screen_would_show_the_same_number": (_round_as_shown("hemoglobin_g_dl", hb_declared)
                                                      == _round_as_shown("hemoglobin_g_dl", hb_core)),
            "comparable": True, "outside_the_Derived_view": True}
        rows["volume_and_haemoglobin"]["fields_comparable"] = 1
        rows["volume_and_haemoglobin"]["fields_the_screen_shows_identically"] = int(
            rows["volume_and_haemoglobin"]["per_core_field"]["blood_haemoglobin"][
                "the_screen_would_show_the_same_number"])
        rows["volume_and_haemoglobin"]["arrival_is_exact"] = rows["volume_and_haemoglobin"][
            "per_core_field"]["blood_haemoglobin"]["the_screen_would_show_the_same_number"]
        rows["respiration_and_acid_base"]["the_acid_base_half_cannot_be_measured_here"] = (
            core_computability()[case]["respiration_and_acid_base"].get("refusal"))
        out[case] = rows
    return out


# == 4 · paso 4 y paso 5 · qué mueve cada motor en el MISMO encuentro ==========================================
#: Los brazos de manejo. Son los cuatro de `test_observable_transfer_analysis.ARMS`, reutilizados y no reinventados,
#: porque comparar dos dominios sobre brazos distintos no compara nada.
def _arms() -> dict:
    import test_observable_transfer_analysis as published
    return dict(published.ARMS)


#: Los campos del encuentro vivo que se graban minuto a minuto, por dominio. Un dominio cuyo valor sólo aparece al
#: pedir un examen se graba pidiéndolo, que es como el residente lo ve.
LIVE_FIELDS = {
    "arterial_pressure": ("sbp", "dbp"),
    "perfusion_and_capillary_refill": ("crt", "peripheral_perfusion", "extremities"),
    "heart_rate": ("hr",),
    "lactate": ("lactate_mmol_l",),
    "volume_and_haemoglobin": ("hemoglobin_g_dl",),
    "respiration_and_acid_base": ("respiratory_rate", "pco2_mm_hg", "ph", "bicarbonate_mmol_l"),
    "consciousness": ("mental_status",),
}
#: Los exámenes que hay que pedir para que un valor exista en la pantalla, y cada cuántos minutos se repiten.
#: **«order a complete blood count» no sirve**: medido, en esta familia no produce ningún resultado, y «order
#: hemoglobin» sí. Es una conducta del lector congelado, se declara y no se repara (`TD-672`).
LAB_ORDERS = ("order a lactate", "order hemoglobin", "order a venous blood gas")
#: Las cuatro frases medidas, para que la de arriba no parezca una preferencia de estilo. El valor es
#: `(produce el diagnóstico `hemoglobin`, la nota)`, y no una frase: una prueba que decidiera por el texto de la
#: nota leería «produce» dentro de «no produce».
CBC_PHRASES_MEASURED = {"order a complete blood count": (False, "ningún diagnóstico en `gi_bleed`"),
                        "order a CBC": (False, "ningún diagnóstico en `gi_bleed`"),
                        "order hemoglobin": (True, "el diagnóstico `hemoglobin`"),
                        "check a hemoglobin": (True, "el diagnóstico `hemoglobin`")}
LAB_EVERY = 20


@functools.lru_cache(maxsize=1)
def live_encounters() -> dict:
    """**Un encuentro real por caso y por brazo, con los dos motores corriendo, y los nueve dominios a la vez.**

    Una sola pasada, no nueve: medir cada dominio en su propio encuentro haría que las diferencias entre dominios
    pudieran venir del encuentro. Los exámenes se piden de verdad, cada veinte minutos, porque la hemoglobina, el
    lactato y el gas **no existen en la pantalla** hasta que alguien los pide, y esa es parte de su itinerario.
    """
    import family_engine
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    out = {}
    for case in CASES:
        for arm, orders in _arms().items():
            with ev.shadow(rs.MODE_SHADOW_COMPARE):
                encounter = acceptance.Encounter(case)
                shadow = encounter.shadow
                legacy, labs = {}, {}

                def record(state=encounter.state, store=legacy, lab=labs):
                    minute = int(state.get("sim_time") or 0)
                    observable = dict(state.get("observable") or {})
                    family_state = dict(state.get("family_state") or {})
                    row = {field: observable.get(field)
                           for group in LIVE_FIELDS.values() for field in group if field in observable}
                    row["endoscopy_at"] = family_state.get("endoscopy_at")
                    row["hemostasis_relief"] = family_state.get("hemostasis_relief")
                    row["perfusion_recovered_min"] = family_state.get("perfusion_recovered_min")
                    for name, result in (state.get("diagnostics") or {}).items():
                        for field, value in (result or {}).items():
                            if field in {"lactate_mmol_l", "hemoglobin_g_dl", "pco2_mm_hg", "ph",
                                         "bicarbonate_mmol_l"}:
                                row[field] = value
                                lab.setdefault(field, {})[minute] = value
                    store[minute] = row

                record()
                for minute in range(1, LONG_MINUTES + 1):
                    if minute in orders:
                        encounter.order(orders[minute])
                    if minute % LAB_EVERY == 1:
                        for text in LAB_ORDERS:
                            encounter.order(text)
                    before = shadow.capture(encounter.state)
                    result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                    shadow.observe_time(before, encounter.state, result)
                    record()
                core = {}
                for item in getattr(shadow, "minutes", []) or []:
                    derived = getattr(item, "derived", None)
                    derived = derived if isinstance(derived, dict) else (
                        derived.to_dict() if hasattr(derived, "to_dict") else None)
                    if derived:
                        core[int(getattr(item, "minute"))] = derived
            out[f"{case}|{arm}"] = {"legacy": legacy, "core": core, "lab_minutes": {
                field: tuple(sorted(minutes)) for field, minutes in labs.items()}}
    return out


#: Qué campo del encuentro vivo corresponde a qué cantidad del núcleo, para poder restar. Donde no hay par, se dice.
COMPARABLE_PAIRS = {
    "arterial_pressure": (("sbp", "sbp"), ("dbp", "dbp")),
    "perfusion_and_capillary_refill": (("crt", "crt_s"),),
    "heart_rate": (("hr", "pulse_rate_bpm"),),
    "lactate": (("lactate_mmol_l", "lactate"),),
    "respiration_and_acid_base": (("respiratory_rate", "respiratory_rate"),),
    "consciousness": ((("mental_status", "consciousness_level"),)),
}


@functools.lru_cache(maxsize=1)
def engine_divergence() -> dict:
    """**Dónde se separan los dos motores, dominio por dominio, sobre los mismos encuentros.**

    Es la mitad numérica del paso 7 (qué pasaría si los dos escribieran) y, a la vez, el paso 4 leído del encuentro
    real en vez de una sonda: un brazo que transfunde y otro que no dicen qué hace cada motor con la intervención.
    La consciencia no se resta —una palabra no se resta de un entero— y se mide de otra manera: cuántos minutos la
    sala y el núcleo discrepan en si el paciente está o no alerta.
    """
    import family_engine as fe
    runs, out = live_encounters(), {}
    ladder = tuple(getattr(fe, "_MENTAL_LADDER", ("Unresponsive", "Obtunded", "Drowsy", "Alert")))
    for key, run in runs.items():
        legacy, core = run["legacy"], run["core"]
        shared = sorted(set(legacy) & set(core))
        rows = {}
        for name in THE_NINE:
            pairs = COMPARABLE_PAIRS.get(name, ())
            if name == "consciousness":
                points = []
                for minute in shared:
                    word, level = legacy[minute].get("mental_status"), core[minute].get("consciousness_level")
                    if word is None or level is None:
                        continue
                    legacy_alert = word == ladder[-1] if ladder else word == "Alert"
                    points.append({"minute": minute, "legacy_word": word, "core_level": int(level),
                                   "they_disagree_about_alertness": legacy_alert != (int(level) == 0)})
                rows[name] = {"comparable_minutes": len(points),
                              "minutes_they_disagree_about_alertness": sum(
                                  1 for row in points if row["they_disagree_about_alertness"]),
                              "legacy_words_seen": tuple(sorted({row["legacy_word"] for row in points})),
                              "core_levels_seen": tuple(sorted({row["core_level"] for row in points})),
                              "why_not_subtracted": "una palabra no se resta de un entero"}
                continue
            if not pairs:
                rows[name] = {"comparable_minutes": 0, "no_pair": True,
                              "why": "no hay un par (campo vivo, cantidad del núcleo) que restar en este dominio"}
                continue
            per_pair = {}
            for app_field, core_field in pairs:
                points = []
                for minute in shared:
                    shown, computed = legacy[minute].get(app_field), core[minute].get(core_field)
                    if shown is None or computed is None:
                        continue
                    as_shown = _round_as_shown(app_field, computed)
                    points.append({"minute": minute, "legacy": float(shown), "core": round(float(computed), 4),
                                   "gap": round(float(computed) - float(shown), 4),
                                   "the_screen_would_change": as_shown != _round_as_shown(app_field, shown)})
                worst = max(points, key=lambda row: abs(row["gap"])) if points else None
                per_pair[f"{app_field}<-{core_field}"] = {
                    "comparable_minutes": len(points),
                    "worst_gap": None if worst is None else worst["gap"],
                    "worst_at_minute": None if worst is None else worst["minute"],
                    "minutes_the_screen_would_change": sum(1 for row in points if row["the_screen_would_change"]),
                    "legacy_span": None if not points else (points[0]["legacy"], points[-1]["legacy"]),
                    "core_span": None if not points else (points[0]["core"], points[-1]["core"])}
            rows[name] = {"per_pair": per_pair,
                          "comparable_minutes": max(row["comparable_minutes"] for row in per_pair.values())}
        out[key] = rows
    return out


@functools.lru_cache(maxsize=1)
def mapped_interventions() -> dict:
    """**Qué intervenciones de los brazos sabe leer el adaptador registrado, y cuáles declara como hueco.**

    Sin esto, la divergencia del brazo con vasopresor se leería como un desacuerdo fisiológico cuando es otra cosa:
    el adaptador registrado **no mapea la norepinefrina**, de modo que en ese brazo los dos motores no están
    tratando al mismo paciente con lo mismo. Decirlo es parte de no inflar la medición.
    """
    import types
    adapter = _adapter()

    def event(kind, minute, action=None, **extra):
        return types.SimpleNamespace(kind=kind, minute=minute, order_id=f"{kind}-{minute}",
                                     action=action or {}, receipt={}, **extra)

    probes = {
        "two_units_of_blood": [event("blood", 5, {"units": 2})],
        "one_litre_of_crystalloid": [event("fluid", 5, {"volume_ml": 1000, "units": 1000})],
        "oxygen_at_40_percent": [event("oxygen", 5, fio2_after=0.4)],
        "norepinephrine_at_10_mcg_min": [event("infusion", 5, {"drug": "norepinephrine", "rate_mcg_min": 10})],
        "endoscopic_haemostasis": [event("procedure", 5, {"procedure": "endoscopy"})],
    }
    rows = {}
    for label, mirrored in probes.items():
        built, gaps = adapter.interventions(mirrored, None)
        rows[label] = {"mapped": bool(built), "writers_built": len(built), "gaps": tuple(str(g) for g in gaps)}
    return {"the_adapter_declares_it_maps": tuple(adapter.maps), "probes": rows,
            "why_it_matters": ("un brazo cuya intervención el adaptador no mapea mide una intervención ausente en "
                               "un motor y presente en el otro, no un desacuerdo de fisiología"),
            "norepinephrine_lives_in": ("runtime_tone_support (la Enmienda 3), que NINGÚN adaptador registrado "
                                        "declara: la autoridad viva la ejecuta por su propia concesión, no por el "
                                        "adaptador de sombra")}


# == 5 · paso 6 · qué lee la aplicación, a qué coste, y qué ejecuta de verdad un encuentro =====================
#: Los campos con que se censa cada dominio en el árbol de la aplicación. Son los nombres que la aplicación usa, no
#: los del núcleo: el censo mide lectores de la aplicación.
CENSUS_FIELDS = {
    "arterial_pressure": ("sbp", "dbp", "map"),
    "perfusion_and_capillary_refill": ("crt", "peripheral_perfusion", "extremities"),
    "heart_rate": ("hr",),
    "volume_and_haemoglobin": ("hemoglobin_g_dl",),
    "lactate": ("lactate_mmol_l",),
    "respiration_and_acid_base": ("respiratory_rate", "pco2_mm_hg", "ph", "bicarbonate_mmol_l"),
    "consciousness": ("mental_status",),
    "definitive_source_control": ("endoscopy_at", "hemostasis_relief"),
    "deterioration_recovery_relapse": ("perfusion_recovered_min", "hemostasis_relief"),
}


@functools.lru_cache(maxsize=1)
def reader_census() -> dict:
    """El censo de lectores de cada dominio, con la máquina publicada y **sin cambiarla**.

    La reutilización se declara de dos maneras. Primero, el dominio de presión se vuelve a censar y su resultado es
    el control de fidelidad. Segundo, el árbol se recorre **una vez** y sólo se recalculan los sitios de lectura por
    dominio, que es la única parte que depende del dominio; que ese atajo da exactamente lo mismo que volver a
    recorrer el árbol entero se comprueba en `test_gi_domain_sequence.py`, no se supone.
    """
    from unittest import mock
    import test_integration_cost_analysis as cost
    base = cost.world()
    out = {}
    for name, fields in CENSUS_FIELDS.items():
        with mock.patch.object(cost, "FIELDS", tuple(fields)):
            sites = cost.reader_sites(base["sources"])
        state = dict(base)
        state["sites"] = sites
        rows = cost.classification(state)
        tiers = {}
        for row in rows:
            tiers[row["nivel"]] = tiers.get(row["nivel"], 0) + 1
        out[name] = {"fields": tuple(fields), "sites": len(rows),
                     "modules": len({row["module"] for row in rows}),
                     "reads": sum(row["reads"] for row in rows),
                     "by_tier": {tier: tiers.get(tier, 0) for tier in cost.TIER_NAMES},
                     "sealed_sites": tuple(sorted(row["site"] for row in rows if row["sello"])),
                     "persistence_sites": tuple(sorted(row["site"] for row in rows if row["persistencia"])),
                     "cheapest_screen_sites_with_no_dependents": tuple(sorted(
                         row["site"] for row in rows
                         if row["nivel"] == "N1_PANTALLA" and row["dependientes"] == 0))[:5]}
    out["_the_control"] = ("el dominio de presión se censa de nuevo con la misma máquina: es el único ya "
                          "transferido, así que su censo es la referencia de que la reutilización es fiel")
    return out


@functools.lru_cache(maxsize=1)
def executed_readers() -> dict:
    """**Cuáles de esos sitios ejecuta de verdad un encuentro de hemorragia digestiva, los nueve dominios a la vez.**

    Una sola pasada perfilada, no nueve: así la atribución por dominio no depende de nueve encuentros distintos.
    Cubre la ruta del MOTOR —un encuentro real con una transfusión y los exámenes pedidos— y **no** la ruta de la
    página de Streamlit, cuyos lectores son otros: eso se dice, no se esconde.
    """
    import sys
    from unittest import mock
    import family_engine
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    import test_integration_cost_analysis as cost
    base = cost.world()
    per_domain, all_sites = {}, {}
    for name, fields in CENSUS_FIELDS.items():
        with mock.patch.object(cost, "FIELDS", tuple(fields)):
            sites = cost.reader_sites(base["sources"])
        per_domain[name] = set(sites)
        for site in sites:
            all_sites.setdefault(site, set()).add(name)
    modules = {site.split("::", 1)[0] for site in all_sites}
    seen: dict = {}

    def profile(frame, kind, _arg):
        if kind != "call":
            return None
        code = frame.f_code
        key = f"{code.co_filename.rsplit('/', 1)[-1]}::{code.co_name}"
        if key.split("::", 1)[0] in modules and key in all_sites:
            seen[key] = seen.get(key, 0) + 1
        return None

    sys.setprofile(profile)
    try:
        with ev.shadow(rs.MODE_SHADOW_COMPARE):
            encounter = acceptance.Encounter(CASES[0])
            shadow = encounter.shadow
            for minute in range(1, 41):
                if minute == 5:
                    encounter.order("transfuse 2 units of packed red blood cells")
                if minute == 10:
                    for text in LAB_ORDERS:
                        encounter.order(text)
                before = shadow.capture(encounter.state)
                result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                shadow.observe_time(before, encounter.state, result)
            family_engine.clinical_update(encounter.state)
            family_engine.current_findings(encounter.state)
    finally:
        sys.setprofile(None)
    classified = {}
    for name, fields in CENSUS_FIELDS.items():
        with mock.patch.object(cost, "FIELDS", tuple(fields)):
            sites = cost.reader_sites(base["sources"])
        state = dict(base)
        state["sites"] = sites
        classified[name] = {row["site"]: row for row in cost.classification(state)}
    out = {}
    for name in THE_NINE:
        executed = {site: count for site, count in seen.items() if site in per_domain[name]}
        sealed = tuple(sorted(site for site in executed if classified[name].get(site, {}).get("sello")))
        out[name] = {
            "executed_sites": len(executed),
            "calls": dict(sorted(executed.items())),
            "sealed_among_them": sealed,
            # `None` cuando el encuentro perfilado no ejecutó ningún sitio de ese dominio: decir «todos
            # sellados» de un conjunto vacío sería cierto y engañoso a la vez.
            "all_of_them_are_sealed": (len(sealed) == len(executed)) if executed else None,
            "levels": {site: classified[name].get(site, {}).get("nivel") for site in sorted(executed)}}
    out["_what_the_profiler_covers"] = (
        "la ruta del motor de un encuentro real de hemorragia digestiva con una transfusión y tres exámenes "
        "pedidos; NO cubre la ruta de la página de Streamlit")
    return out


@functools.lru_cache(maxsize=1)
def routing_state() -> dict:
    """**Cuántos lectores consumen HOY un resultado del núcleo**, leído de las vistas y no declarado aquí.

    Es el cuarto indicador del punto 1 del mandato. Se mide en los dos sentidos: lectores que piden el valor POR LA
    VISTA (enrutados) y lectores a los que la vista tiene permitido darles el valor COMÚN, que no es lo mismo y hoy
    no coinciden.
    """
    import observable_view as ov
    import perfusion_view as rv
    import physiology_view as pv
    import runtime_pressure_grant as grant
    import runtime_shadow as rs
    views = {"physiology_view (presión)": pv, "perfusion_view (relleno)": rv,
             "observable_view (estado mental)": ov}
    rows = {}
    for label, module in views.items():
        routed = dict(getattr(module, "ROUTED_READERS", {}) or {})
        common = tuple(sorted(getattr(module, "COMMON_VIEW_READERS", ()) or ()))
        rows[label] = {"routed_readers": len(routed), "which": tuple(sorted(routed)),
                       "readers_allowed_the_common_value": common,
                       "unrouted_domain_readers_remain": getattr(module, "UNROUTED_DOMAIN_READERS_REMAIN", None)}
    live = dict(grant.LIVE_GRANT)
    return {
        "views": rows,
        "routed_readers_in_total": sum(row["routed_readers"] for row in rows.values()),
        "readers_consuming_a_common_result": sum(len(row["readers_allowed_the_common_value"])
                                                 for row in rows.values()),
        "the_only_path_a_core_value_reaches_the_resident": (
            "la autoridad viva escribe el campo vivo del observable en un minuto que comprometió, y el lector lo "
            "recibe de ahí; una vista NUNCA devuelve el valor del núcleo (`pressure_for` y `refill_for` devuelven "
            "siempre el heredado)"),
        "the_live_grant": {"domain": tuple(live.get("domain") or ()), "cases": tuple(live.get("cases") or ()),
                           "id": live.get("grant_id") or live.get("id")},
        "COMMON_CORE_RUNTIME_AUTHORITY": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def candidate_layers() -> dict:
    """**Dónde vive el candidato de cada dominio y si el tiempo de ejecución lo alcanza.**

    Reutiliza `test_shadow_core_isolation._reachable()` sin cambiarla. Es la medición que convierte «está
    implementado» en «está implementado donde algo puede leerlo»: un mecanismo en un paquete que la guarda de
    aislamiento mantiene fuera del alcance del tiempo de ejecución **no puede** sostener ningún observable, por
    correcto que sea.
    """
    import test_shadow_core_isolation as isolation
    reachable = isolation._reachable(isolation.RUNTIME_ROOTS)
    rows = {}
    for name, domain in DOMAINS.items():
        layer = domain["candidate_layer"]
        top = None if layer is None else layer.split(".", 1)[0]
        rows[name] = {
            "candidate_layer": layer,
            "top_level_package": top,
            "the_runtime_reaches_it": None if top is None else (top in reachable),
            "is_a_development_only_package": bool(top in isolation.DEVELOPMENT_ONLY_PACKAGES) if top else False}
    return {"per_domain": rows,
            "modules_the_runtime_reaches": len(reachable),
            "development_only_packages": tuple(sorted(isolation.DEVELOPMENT_ONLY_PACKAGES)),
            "the_declared_crossings": tuple(sorted(isolation.DECLARED_CROSSINGS)),
            "what_this_measures": ("el cierre de imports desde las raíces del tiempo de ejecución; un paquete que "
                                   "no está en ese cierre no lo puede leer ninguna pantalla")}


# == 6 · el orden de transferencia, derivado y no intuido =====================================================
@functools.lru_cache(maxsize=1)
def transferability() -> dict:
    """**Las tres mitades del criterio, con su control.** El criterio tiene que elegir también a la presión.

    1. que el núcleo **produzca** el dominio para esta familia (una negativa del perfil es descalificatoria y no un
       matiz);
    2. que el **arribo** salga exacto *como la pantalla lo muestra*, en los dos casos de GI y en los 15 del banco;
    3. que el movimiento sea el **mecanismo de la propia enfermedad**, no una caída hacia el basal.

    Y, por encima de las tres, el **coste de censo**, que ordena dentro de los que las cumplen y nunca por encima
    de ellas: un dominio barato que el núcleo no calcula sigue sin ser transferible.
    """
    import test_observable_transfer_analysis as published
    bank = published.per_observable()
    computes, arrival = core_computability(), arrival_in_gi()
    movement, census = movement_in_gi(), reader_census()
    visible = visible_movement_in_gi()
    rows = {}
    for name, domain in DOMAINS.items():
        core_fields = domain["core_fields"]
        bank_rows = [bank[field] for field in core_fields if field in bank]
        bank_exact = all(row["cases_whose_arrival_is_exact"] == row["cases_with_a_declared_arrival"]
                         for row in bank_rows) if bank_rows else None
        worst = None
        for row in bank_rows:
            if row["the_worst_arrival_jump"] is not None:
                worst = row["the_worst_arrival_jump"] if worst is None or abs(row["the_worst_arrival_jump"]) > abs(
                    worst) else worst
        disease_families = sorted({family for row in bank_rows
                                   for family in row["families_where_the_movement_is_the_disease"]})
        # El movimiento EN ESTA FAMILIA se mide aquí y no se deduce del banco: la hemoglobina y el gas no están en
        # la tabla publicada, y un hueco de tabla no es un «no se mueve».
        gi_movement = all(movement[case][name]["the_movement_is_the_disease"] for case in CASES)
        gi_movement_in_either = any(movement[case][name]["the_movement_is_the_disease"] for case in CASES)
        gi_arrival = all(arrival[case][name]["arrival_is_exact"] for case in CASES
                         if arrival[case][name]["arrival_is_exact"] is not None)
        gi_arrival = gi_arrival if any(arrival[case][name]["arrival_is_exact"] is not None for case in CASES) else None
        rows[name] = {
            "the_core_computes_it_for_this_family": all(computes[case][name]["computes"] for case in CASES),
            "arrival_is_exact_in_the_two_gi_cases": gi_arrival,
            "arrival_is_exact_in_the_fifteen_bank_cases": bank_exact,
            "the_worst_bank_arrival_jump": worst,
            "bank_cases_whose_arrival_is_exact": tuple(
                (field, bank[field]["cases_whose_arrival_is_exact"], bank[field]["cases_with_a_declared_arrival"])
                for field in core_fields if field in bank),
            "families_where_the_movement_is_the_disease": tuple(disease_families),
            "the_movement_is_the_disease_in_gi": gi_movement,
            "the_resident_would_see_it_move_in_gi": all(
                visible[case][name]["the_resident_would_see_it_move"] for case in CASES),
            "minutes_of_visible_movement_in_gi": tuple(
                visible[case][name]["minutes_of_visible_movement"] for case in CASES),
            "the_resident_would_see_it_move_in_gi_within_120": all(
                visible[case][name]["the_resident_would_see_it_move_within_120"] for case in CASES),
            "minutes_of_visible_movement_in_gi_within_120": tuple(
                visible[case][name]["minutes_of_visible_movement_in_120"] for case in CASES),
            "the_movement_is_the_disease_in_at_least_one_gi_case": gi_movement_in_either,
            "the_movement_measured_here_and_in_the_bank_agree": (
                None if not bank_rows else gi_movement_in_either == (FAMILY in disease_families)),
            "census_sites": census[name]["sites"],
            "transferred_today": domain["transferred_today"],
        }
    control = rows["arterial_pressure"]
    return {
        "per_domain": rows,
        "the_control": {
            "which": "arterial_pressure",
            "it_passes_every_gate": bool(control["the_core_computes_it_for_this_family"]
                                         and control["arrival_is_exact_in_the_two_gi_cases"]
                                         and control["arrival_is_exact_in_the_fifteen_bank_cases"]
                                         and control["the_movement_is_the_disease_in_gi"]
                                         and control["the_resident_would_see_it_move_in_gi_within_120"]),
            "why_it_matters": ("es el único dominio que de verdad se transfirió: un criterio que no lo eligiera a "
                               "él no serviría para elegir a nadie, por barato que fuese el que eligiera")},
        "cost_never_overrides_a_gate": ("la presión es el dominio MÁS caro del censo (115 sitios) y aun así es el "
                                        "que se transfirió: el coste ordena, no califica"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def the_order() -> dict:
    """**El orden defendible de transferencia, derivado de las compuertas y del coste, y no intuido.**

    Hay DOS órdenes, y mezclarlos sería el error. La concesión que existe nombra **dos casos de una familia**, así
    que el alcance natural de la siguiente transferencia es el mismo: por eso la compuerta del arribo que califica
    es la de **los dos casos de GI**. El arribo del banco entero se publica al lado y califica otra cosa —una
    transferencia de banco— y se dice cuál de los dos órdenes es cuál en vez de elegir el que conviene.

    Las compuertas, en orden de dureza y todas medidas:

    1. el núcleo **produce** el dominio para esta familia;
    2. el **arribo** sale exacto como la pantalla lo muestra;
    3. el movimiento es el **mecanismo de la propia enfermedad**;
    4. el residente **vería moverse** el valor dentro del horizonte publicado de 120 minutos;
    5. existe un **sitio donde escribirlo**: hoy, `state["observable"]`.

    El **coste de censo ordena dentro de los que las cumplen y nunca por encima de ellas**: la presión es el dominio
    más caro de los nueve y es el único transferido.
    """
    rows = transferability()["per_domain"]
    targets = write_targets()["per_domain"]
    GATES = ("the_core_computes_it_for_this_family", "arrival_is_exact", "the_movement_is_the_disease_in_gi",
             "the_resident_would_see_it_move_in_gi_within_120", "a_write_target_exists_today")

    def evaluate(name, row, scope):
        arrival = (row["arrival_is_exact_in_the_two_gi_cases"] if scope == "gi"
                   else row["arrival_is_exact_in_the_fifteen_bank_cases"])
        return (bool(row["the_core_computes_it_for_this_family"]), bool(arrival),
                bool(row["the_movement_is_the_disease_in_gi"]),
                bool(row["the_resident_would_see_it_move_in_gi_within_120"]),
                bool(targets[name]["a_write_target_exists_today"]))

    out = {}
    for scope in ("gi", "bank"):
        candidates, blocked = [], []
        for name, row in rows.items():
            if row["transferred_today"]:
                continue
            gates = evaluate(name, row, scope)
            if all(gates):
                candidates.append((row["census_sites"], name))
            else:
                blocked.append({"domain": name,
                                "fails": tuple(gate for gate, ok in zip(GATES, gates) if not ok),
                                "census_sites": row["census_sites"],
                                "minutes_of_visible_movement_in_gi": row["minutes_of_visible_movement_in_gi"],
                                "minutes_of_visible_movement_in_gi_within_120":
                                    row["minutes_of_visible_movement_in_gi_within_120"]})
        ranked = [name for _, name in sorted(candidates)]
        control = evaluate("arterial_pressure", rows["arterial_pressure"], scope)
        out[scope] = {"qualified_and_ranked_by_census_cost": tuple(ranked),
                      "the_cost_of_each": {name: rows[name]["census_sites"] for name in ranked},
                      "blocked_and_why": tuple(blocked),
                      "the_control_passes_every_gate": all(control),
                      "control_gates": dict(zip(GATES, control))}
    gi = out["gi"]["qualified_and_ranked_by_census_cost"]
    after_refill = tuple(name for name in gi if name != "perfusion_and_capillary_refill")
    return {
        "already_transferred": tuple(name for name, row in rows.items() if row["transferred_today"]),
        "the_gates": GATES,
        "scoped_to_this_family": out["gi"],
        "scoped_to_the_whole_bank": out["bank"],
        "the_recommended_order_for_this_family": gi,
        "the_next_one_after_the_refill": after_refill[0] if after_refill else None,
        "and_then": after_refill[1] if len(after_refill) > 1 else None,
        "why_the_refill_goes_first_even_though_it_is_not_the_cheapest": (
            "porque el mandato aprobó priorizarlo y su plomería ya está hecha; este orden dice quién va DESPUÉS, "
            "con el mismo criterio y los mismos números"),
        "cost_never_overrides_a_gate": ("la presión es el dominio MÁS caro del censo (115 sitios) y es el único "
                                        "transferido: el coste ordena, no califica"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def movement_in_gi() -> dict:
    """**¿El núcleo mueve este dominio por el mecanismo de la hemorragia, o decae hacia su basal?**

    Se mide corriendo la familia **con** el escritor de su enfermedad y **sin ningún escritor**. Hace falta además
    del criterio publicado por una razón concreta: la hemoglobina y el gas no están en la vista `Derived`, así que
    el criterio publicado no los cubría y su ausencia se leería como «no se mueve», que es falso en un caso y
    cierto en el otro. Medirlo aquí evita confundir un hueco de la tabla con un hallazgo.
    """
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    adapter = _adapter()
    out = {}
    for case in CASES:
        anchors = adapter.anchors(case, "midpoint")
        profile = adapter.profile("midpoint")
        with_writers = integration.run(anchors, list(adapter.writers(case, "midpoint")), LONG_MINUTES,
                                       profile).states
        without = integration.run(anchors, (), LONG_MINUTES, profile).states
        rows = {}
        for name, domain in DOMAINS.items():
            per_field = {}
            for field in domain["core_fields"]:
                a = dv.derive(with_writers[0], anchors, profile).to_dict().get(field)
                b = dv.derive(with_writers[-1], anchors, profile).to_dict().get(field)
                c = dv.derive(without[0], anchors, profile).to_dict().get(field)
                d = dv.derive(without[-1], anchors, profile).to_dict().get(field)
                sixty = dv.derive(with_writers[MINUTES], anchors, profile).to_dict().get(field)
                if None in (a, b, c, d):
                    continue
                moved, bare = round(float(b) - float(a), 4), round(float(d) - float(c), 4)
                per_field[field] = {"with_the_disease_writer": moved, "with_no_writer_at_all": bare,
                                    "at_minute_60_with_the_disease_writer":
                                        None if sixty is None else round(float(sixty) - float(a), 4),
                                    "the_movement_is_the_disease": abs(moved - bare) > 1e-9}
            rows[name] = {"per_core_field": per_field,
                          "the_movement_is_the_disease": any(
                              row["the_movement_is_the_disease"] for row in per_field.values())}
        # La hemoglobina, por su propia puerta: el criterio publicado no la cubría.
        hb_with = (round(float(dv.blood_haemoglobin(with_writers[-1].blood, anchors, profile))
                         - float(dv.blood_haemoglobin(with_writers[0].blood, anchors, profile)), 4))
        hb_without = (round(float(dv.blood_haemoglobin(without[-1].blood, anchors, profile))
                            - float(dv.blood_haemoglobin(without[0].blood, anchors, profile)), 4))
        rows["volume_and_haemoglobin"]["per_core_field"]["blood_haemoglobin"] = {
            "with_the_disease_writer": hb_with, "with_no_writer_at_all": hb_without,
            "the_movement_is_the_disease": abs(hb_with - hb_without) > 1e-9,
            "outside_the_Derived_view": True}
        rows["volume_and_haemoglobin"]["the_movement_is_the_disease"] = abs(hb_with - hb_without) > 1e-9
        # Y el volumen circulante, que es el otro medio dominio y sí tiene una cantidad propia.
        rows["_horizon"] = {"minutes": LONG_MINUTES,
                            "why": ("ciento veinte minutos, que es el horizonte de los conjuntos de trayectorias de "
                                    "GI ya publicados; el de sesenta se publica al lado porque es el que la sombra "
                                    "corre en un encuentro, y en él tres dominios no se mueven de forma visible")}
        rows["volume_and_haemoglobin"]["circulating_volume_ml_eq"] = {
            "with_the_disease_writer": round(float(with_writers[-1].blood.volume_ml), 2),
            "with_no_writer_at_all": round(float(without[-1].blood.volume_ml), 2),
            "shed_ml": round(float(with_writers[-1].blood.shed_ml), 2)}
        out[case] = rows
    return out


@functools.lru_cache(maxsize=1)
def visible_movement_in_gi() -> dict:
    """**¿Llegaría el residente a ver moverse el valor del núcleo, con el redondeo de la pantalla?**

    La cuarta mitad del criterio, y hace falta: un dominio puede moverse por el mecanismo de su enfermedad y moverse
    tan poco que, redondeado como la pantalla lo muestra, **nunca cambie**. Transferir un número que no se mueve no
    es una transferencia: es cambiar de dueño un valor constante. La cuenta es cuántos de los sesenta minutos el
    valor mostrado difiere del mostrado al llegar, y el redondeo es el del motor heredado, declarado arriba.

    No descalifica a un dominio que **debe** estar plano (la saturación en hemorragia digestiva lo está, y C-D3
    cerró que eso es correcto); por eso se publica como cuenta y se usa para ordenar y para calificar sólo donde el
    movimiento clínicamente esperado es el de la propia enfermedad, que es el caso de los nueve de este encargo.
    """
    import clinical_core.derived as dv
    adapter = _adapter()
    out = {}
    for case in CASES:
        anchors, profile, states = _run(case, LONG_MINUTES)
        per_domain = {}
        for name, domain in DOMAINS.items():
            per_field = {}
            for field in domain["core_fields"]:
                app_field = _app_field(field)
                series = [dv.derive(state, anchors, profile).to_dict().get(field) for state in states]
                if any(value is None for value in series):
                    continue
                shown = [_round_as_shown(app_field, value) for value in series]
                per_field[field] = {
                    "app_field": app_field, "shown_at_arrival": shown[0],
                    "shown_at_minute_60": shown[MINUTES], "shown_at_minute_120": shown[-1],
                    "minutes_the_shown_value_differs_from_arrival": sum(
                        1 for value in shown[1:MINUTES + 1] if value != shown[0]),
                    "minutes_in_120_the_shown_value_differs_from_arrival": sum(
                        1 for value in shown[1:] if value != shown[0]),
                    "distinct_shown_values_in_120": len(set(shown))}
            hb = None
            if name == "volume_and_haemoglobin":
                shown = [_round_as_shown("hemoglobin_g_dl", dv.blood_haemoglobin(state.blood, anchors, profile))
                         for state in states]
                hb = {"app_field": "hemoglobin_g_dl", "shown_at_arrival": shown[0],
                      "shown_at_minute_60": shown[MINUTES], "shown_at_minute_120": shown[-1],
                      "minutes_the_shown_value_differs_from_arrival": sum(
                          1 for value in shown[1:MINUTES + 1] if value != shown[0]),
                      "minutes_in_120_the_shown_value_differs_from_arrival": sum(
                          1 for value in shown[1:] if value != shown[0]),
                      "distinct_shown_values_in_120": len(set(shown)), "outside_the_Derived_view": True}
                per_field["blood_haemoglobin"] = hb
            per_domain[name] = {
                "per_core_field": per_field,
                "the_resident_would_see_it_move": any(
                    row["minutes_the_shown_value_differs_from_arrival"] > 0 for row in per_field.values()),
                "the_resident_would_see_it_move_within_120": any(
                    row["minutes_in_120_the_shown_value_differs_from_arrival"] > 0 for row in per_field.values()),
                "minutes_of_visible_movement": max(
                    [row["minutes_the_shown_value_differs_from_arrival"] for row in per_field.values()] or [0]),
                "minutes_of_visible_movement_in_120": max(
                    [row["minutes_in_120_the_shown_value_differs_from_arrival"] for row in per_field.values()]
                    or [0])}
        out[case] = per_domain
    return out


# == 7 · dónde se escribiría el valor del núcleo, que no es el mismo sitio para los nueve ======================
@functools.lru_cache(maxsize=1)
def write_targets() -> dict:
    """**Dónde tendría que escribir una autoridad para que el residente viera el valor del núcleo.**

    Es la pieza que ninguna medición anterior tenía, y decide tres de los nueve dominios. El único mecanismo de
    escritura que existe —el de la autoridad viva de desarrollo de presión— escribe **`state["observable"]`** y
    comprueba que no mueve nada fuera de su dominio. Un dominio cuyo valor **no vive en `observable`** no tiene
    hoy ningún sitio donde escribirse: el laboratorio se **recalcula a pedido** desde el estado oculto de la
    familia cada vez que alguien pide el examen.
    """
    import family_engine
    import pilot_acceptance as acceptance
    import runtime_authority as ra
    encounter = acceptance.Encounter(CASES[0])
    # Se avanza el reloj antes de mirar: varios campos del estado oculto (el minuto de la endoscopia, el alivio de
    # la hemostasia, el contador de perfusión recuperada) no existen hasta que el motor corre su primer minuto, y
    # mirar sólo la llegada habría dicho «en ninguna parte» de campos que sí tienen sitio.
    for _ in range(5):
        family_engine.advance_clinical_time(encounter.state, 1, label="exam")
    observable = dict(encounter.state.get("observable") or {})
    family_state = dict(encounter.state.get("family_state") or {})
    rows = {}
    for name, domain in DOMAINS.items():
        in_observable = tuple(sorted(field for field in domain["app_fields"] if field in observable))
        in_family_state = tuple(sorted(field for field in domain["app_fields"] if field in family_state))
        hidden = tuple(sorted(field for field in domain["app_fields"]
                              if field not in observable and field not in family_state))
        rows[name] = {
            "fields_in_state_observable": in_observable,
            "fields_in_the_hidden_family_state": in_family_state,
            "fields_in_neither_recomputed_on_demand": hidden,
            "a_write_target_exists_today": bool(in_observable) and not hidden,
            "what_would_have_to_be_written": (
                "`state[\"observable\"]`, que es lo que la autoridad viva ya sabe escribir" if in_observable
                and not hidden else
                "el estado OCULTO de la familia, o el resultado del examen que `family_engine::_diagnostic` "
                "recalcula a pedido: ningún mecanismo de autoridad escribe ahí hoy")}
    return {
        "per_domain": rows,
        "the_only_write_mechanism_that_exists": {
            "where": "runtime_authority.AuthoritySite._reassertion",
            "it_writes": "state['observable'] y nada más",
            "AUTHORITY_DOMAIN": tuple(ra.AUTHORITY_DOMAIN),
            "it_checks": "que el conjunto de campos movidos esté contenido en su dominio"},
        "the_observable_fields_of_a_gi_encounter": tuple(sorted(observable)),
        "measured_after_five_minutes_and_not_at_arrival": (
            "varios campos no existen en la llegada y sí en cuanto el motor corre: `map`, `respiratory_support` y "
            "el alivio de la hemostasia entre ellos. Medirlo en el minuto cero habría dicho «en ninguna parte» de "
            "campos que sí tienen sitio, y habría hecho fallar al propio control de la presión"),
        "why_it_matters": ("el laboratorio —hemoglobina, lactato y gas— **no está en `observable`**: "
                           "`family_engine::_diagnostic` lo recalcula cada vez desde `family_state`, así que un "
                           "valor del núcleo no tiene hoy dónde aterrizar, por barato que sea su censo"),
        "status": PROPOSED,
    }


# == 8 · el itinerario de los ocho pasos, por dominio =========================================================
#: Los ocho pasos del punto 7 del mandato anterior, en su orden y con su nombre. No se renumeran.
THE_EIGHT_STEPS = (
    "1_su_fuente_actual",
    "2_que_calcula_el_nucleo",
    "3_sus_condiciones_iniciales",
    "4_su_respuesta_a_las_intervenciones",
    "5_su_consistencia_con_los_demas_observables",
    "6_que_la_aplicacion_lea_el_resultado",
    "7_ausencia_de_doble_autoridad",
    "8_el_retiro_de_la_implementacion_heredada",
)
#: Las dos clases que nunca se mezclan, porque confundirlas hace parecer que falta código cuando falta permiso.
CERTIFICATION = "CERTIFICACION_TECNICA_SOBRE_CANDIDATO_INMUTABLE_NO_ES_UNA_DECISION"
FACULTY = "APROBACION_CLINICA_O_DOCENTE"
ARCHITECTURE = "DECISION_ARQUITECTONICA"
CODE = "CODIGO_QUE_ALGUIEN_TIENE_QUE_ESCRIBIR"


@functools.lru_cache(maxsize=1)
def arrival_is_anchored_or_derived() -> dict:
    """**¿El arribo exacto es una derivación o una copia?** Importa, y distinguirlo evita una lectura falsa.

    Un dominio cuyo valor de llegada el núcleo **copia** del ancla que el caso declara sale exacto por
    construcción: no es una prueba de que el mecanismo reproduzca el paciente, y la compuerta del arribo lo único
    que garantiza es que el residente no vea saltar el número al cambiar de motor. Es **justo la distinción que
    separa esta medición del hallazgo cerrado de la frecuencia cardíaca**: aquel preguntaba si la frecuencia
    intrínseca más una severidad declarada **reproducen** los 124 /min, y la respuesta medida fue que no; éste
    pregunta si el núcleo **arranca** en 124, y la respuesta es que sí porque lo copia. Las dos son ciertas.

    Se mide moviendo el ancla y viendo si el arribo la sigue uno a uno.
    """
    import dataclasses
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import test_observable_transfer_analysis as published
    adapter = _adapter()
    case = CASES[0]
    anchors = adapter.anchors(case, "midpoint")
    profile = adapter.profile("midpoint")
    writers = list(adapter.writers(case, "midpoint"))
    base = dv.derive(integration.run(anchors, writers, 1, profile).states[0], anchors, profile).to_dict()
    rows = {}
    for name, domain in DOMAINS.items():
        per_field = {}
        for field in domain["core_fields"]:
            anchor_name = published.ARRIVAL_ANCHOR.get(field)
            if anchor_name is None or base.get(field) is None:
                continue
            current = getattr(anchors, anchor_name, None)
            if current is None:
                continue
            nudged = float(current) - 4.0 if float(current) > 8.0 else float(current) - 0.5
            try:
                moved_anchors = dataclasses.replace(anchors, **{anchor_name: nudged})
                moved = dv.derive(integration.run(moved_anchors, list(adapter.writers(case, "midpoint")), 1,
                                                  profile).states[0], moved_anchors, profile).to_dict()
            except Exception as error:                                 # noqa: BLE001 - lo dice la fila
                per_field[field] = {"could_not_be_nudged": f"{type(error).__name__}: {error}"}
                continue
            delta_anchor = round(nudged - float(current), 4)
            delta_value = round(float(moved[field]) - float(base[field]), 4)
            per_field[field] = {
                "anchor": anchor_name, "anchor_moved_by": delta_anchor, "arrival_moved_by": delta_value,
                "it_follows_the_anchor_one_to_one": abs(delta_value - delta_anchor) < 1e-6,
                "reading": ("COPIADO del ancla del caso" if abs(delta_value - delta_anchor) < 1e-6
                            else "DERIVADO: el arribo no sigue al ancla uno a uno")}
        rows[name] = {"per_core_field": per_field,
                      "the_arrival_is_a_copy_of_the_case_anchor": bool(per_field) and all(
                          row.get("it_follows_the_anchor_one_to_one") for row in per_field.values())}
    return {"per_domain": rows, "measured_on": case,
            "what_it_does_not_say": ("que un arribo copiado esté mal: un caso autorizado declara su llegada y el "
                                    "núcleo la respeta. Lo que NO demuestra es que el mecanismo reproduzca al "
                                    "paciente, y por eso la compuerta del arribo se lee como «el residente no ve "
                                    "saltar el número», que es lo único que afirma")}


# == 9 · qué significaría «sostenida íntegramente por el núcleo», medido =======================================
#: Lo que el residente ve de un paciente de hemorragia digestiva, campo por campo, con **dónde** lo ve. El panel de
#: constantes se declara aquí y una prueba comprueba que cada nombre aparece de verdad en el cuerpo de
#: `app.py::_vitals_cells`; el laboratorio se comprueba pidiéndolo en un encuentro real.
WHAT_THE_RESIDENT_SEES = {
    "sbp": "panel de constantes · BP · MAP",
    "dbp": "panel de constantes · BP · MAP",
    "map": "panel de constantes · BP · MAP",
    "hr": "panel de constantes · HR",
    "spo2": "panel de constantes · SpO2 · SUPPORT",
    "respiratory_support": "panel de constantes · SpO2 · SUPPORT",
    "respiratory_rate": "panel de constantes · RR · WORK OF BREATHING",
    "work_of_breathing": "panel de constantes · RR · WORK OF BREATHING",
    "crt": "panel de constantes · CRT · EXTREMITIES",
    "extremities": "panel de constantes · CRT · EXTREMITIES",
    "mental_status": "panel de constantes · MENTAL STATUS",
    "peripheral_perfusion": "examen y actualización clínica (derivado del mismo relleno)",
    "hemoglobin_g_dl": "laboratorio, al pedirlo",
    "lactate_mmol_l": "laboratorio, al pedirlo",
    "ph": "gasometría venosa, al pedirla",
    "pco2_mm_hg": "gasometría venosa, al pedirla",
    "bicarbonate_mmol_l": "gasometría venosa, al pedirla",
}
#: Qué dominio es dueño de cada campo que el residente ve. `sim_time` no es un observable y no cuenta.
FIELD_OWNER = {field: name for name, domain in DOMAINS.items() for field in domain["app_fields"]}
FIELD_OWNER.update({"spo2": None, "respiratory_support": None, "work_of_breathing": "respiration_and_acid_base"})


@functools.lru_cache(maxsize=1)
def entirely_sustained() -> dict:
    """**Cuánto falta para que esta familia esté sostenida íntegramente por el núcleo, medido y sin inflar.**

    El denominador es **lo que el residente ve**, no lo que el núcleo calcula: contar sobre las cantidades del
    núcleo daría un porcentaje más alto y mediría otra cosa. Los campos que ningún dominio de los nueve reclama
    —la saturación y el soporte respiratorio— se cuentan en el denominador y **nunca** en el numerador: dejarlos
    fuera subiría el porcentaje sin que nada cambiara para el paciente.

    Y se publican **dos cifras para hoy**, porque sólo una de las dos es la del simulador tal como se entrega:

    * en la configuración **por omisión**, con `COMMON_CORE_RUNTIME_AUTHORITY` en `False` y sin concesión activa,
      **ningún** campo viene del núcleo;
    * en la configuración de **desarrollo publicada**, con la concesión viva y sólo en los minutos que la autoridad
      comprometió, vienen del núcleo los del dominio de presión.
    """
    import runtime_pressure_grant as grant
    import runtime_shadow as rs
    order = the_order()["the_recommended_order_for_this_family"]
    fields = tuple(sorted(WHAT_THE_RESIDENT_SEES))
    owner_of = {field: FIELD_OWNER.get(field) for field in fields}
    unclaimed = tuple(sorted(field for field in fields if owner_of[field] is None))
    live_domain = set(dict(grant.LIVE_GRANT).get("domain") or ())
    today = tuple(sorted(field for field in fields if field in live_domain))
    stages, carried = [], set(today)
    stages.append({
        "stage": 0,
        "what_it_adds": "nada: es el estado de hoy",
        "fields_from_the_core_by_default": 0,
        "fields_from_the_core_under_the_published_development_grant": len(today),
        "which": today,
        "fraction_by_default": "0 / %d" % len(fields),
        "fraction_under_the_grant": "%d / %d" % (len(today), len(fields)),
        "percent_under_the_grant": round(100.0 * len(today) / len(fields), 1)})
    for index, name in enumerate(order, start=1):
        added = tuple(sorted(field for field in fields if owner_of[field] == name))
        carried |= set(added)
        stages.append({
            "stage": index,
            "what_it_adds": DOMAINS[name]["mandate_name"],
            "domain": name,
            "fields_it_adds": added,
            "fields_from_the_core_cumulative": len(carried),
            "fraction": "%d / %d" % (len(carried), len(fields)),
            "percent": round(100.0 * len(carried) / len(fields), 1)})
    remaining = tuple(sorted(field for field in fields if field not in carried))
    return {
        "the_denominator": {"fields": fields, "count": len(fields), "where_each_is_seen": WHAT_THE_RESIDENT_SEES,
                            "why_this_denominator": ("lo que el residente ve; contar sobre las cantidades del "
                                                     "núcleo mediría otra cosa y daría un número más alto")},
        "fields_no_domain_of_the_nine_claims": unclaimed,
        "stages": tuple(stages),
        "after_the_whole_recommended_order": {
            "fields_from_the_core": len(carried), "fraction": "%d / %d" % (len(carried), len(fields)),
            "percent": round(100.0 * len(carried) / len(fields), 1),
            "still_from_the_legacy_engine": remaining,
            "why_it_is_not_100": ("los dominios que el orden recomendado NO alcanza son los que fallan una "
                                  "compuerta: el equilibrio ácido-base (el núcleo se niega), la hemoglobina y el "
                                  "lactato (no hay dónde escribirlos), y la saturación, que no es uno de los "
                                  "nueve")},
        "COMMON_CORE_RUNTIME_AUTHORITY": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        "nothing_here_is_optimised": ("los campos sin dueño se cuentan en el denominador; las etiquetas derivadas "
                                      "se cuentan una por una y no como un solo campo; y la cifra de hoy se "
                                      "publica en sus dos versiones, con y sin la concesión de desarrollo"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def remaining_legacy_dependencies() -> dict:
    """**Las dependencias restantes del motor heredado, contadas una por una y no en bloque.**

    Es el quinto indicador del punto 1. Se cuentan tres cosas distintas, que no se suman: los **sitios de lectura**
    que el censo ve, los **sitios que un encuentro ejecuta de verdad** y los **mecanismos** del motor heredado que
    tendrían que retirarse para que el dominio fuese del núcleo.
    """
    census, executed = reader_census(), executed_readers()
    rows = {}
    for name, domain in DOMAINS.items():
        rows[name] = {
            "legacy_site_that_writes_it_today": domain["legacy_site"],
            "reader_sites_the_census_sees": census[name]["sites"],
            "reader_sites_a_real_encounter_executes": executed[name]["executed_sites"],
            "of_those_in_sealed_modules": len(executed[name]["sealed_among_them"]),
            "all_executed_readers_are_sealed": executed[name]["all_of_them_are_sealed"],
            "executed_readers": tuple(sorted(executed[name]["calls"])),
        }
    total_executed = sorted({site for name in THE_NINE for site in executed[name]["calls"]})
    sealed = sorted({site for name in THE_NINE for site in executed[name]["sealed_among_them"]})
    return {
        "per_domain": rows,
        "the_union": {"distinct_executed_reader_sites": len(total_executed), "which": tuple(total_executed),
                      "of_those_sealed": len(sealed), "which_sealed": tuple(sealed)},
        "domains_whose_executed_readers_are_all_sealed": tuple(
            name for name in THE_NINE if executed[name]["all_of_them_are_sealed"]),
        "the_three_counts_do_not_add_up": ("un sitio del censo que ningún encuentro ejecuta no es una dependencia "
                                           "del paciente; un sitio que se ejecuta cien veces es una sola "
                                           "dependencia. Las tres cuentas miden cosas distintas y se publican "
                                           "aparte a propósito"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def the_split_the_measurement_suggests() -> dict:
    """**Un dominio del mandato que la medición parte en dos, y lo que eso cambia.**

    «Respiración y equilibrio ácido-base» es **un** dominio en el punto 6 y son **dos** cosas medidas: la
    frecuencia respiratoria la calcula el núcleo, se publica en `Derived`, llega exacta, se mueve por la enfermedad
    y tiene dónde escribirse; la PaCO2 y el pH **no se pueden calcular** en esta familia. Partirlo no es una
    reinterpretación del mandato: es decir qué parte está bloqueada y por qué, que es lo que el punto 6 pide.
    Los nueve dominios **no se renumeran**: esto se publica aparte.
    """
    rows = transferability()["per_domain"]["respiration_and_acid_base"]
    targets = write_targets()["per_domain"]["respiration_and_acid_base"]
    sustained = entirely_sustained()
    denominator = sustained["the_denominator"]["count"]
    after = sustained["after_the_whole_recommended_order"]["fields_from_the_core"]
    return {
        "the_domain": "respiration_and_acid_base",
        "the_respiratory_rate_half": {
            "the_core_computes_it": True, "published_in_Derived": True,
            "arrival_is_exact_in_gi": rows["arrival_is_exact_in_the_two_gi_cases"],
            "the_movement_is_the_disease_in_gi": rows["the_movement_is_the_disease_in_gi"],
            "minutes_of_visible_movement_in_gi_within_120": rows["minutes_of_visible_movement_in_gi_within_120"],
            "a_write_target_exists": "respiratory_rate" in targets["fields_in_state_observable"],
            "it_would_qualify": True},
        "the_acid_base_half": {
            "the_core_refuses": core_computability()[CASES[0]]["respiration_and_acid_base"].get("refusal"),
            "the_profile_declares": core_computability()[CASES[0]]["respiration_and_acid_base"].get(
                "the_profile_declares"),
            "a_write_target_exists": False,
            "the_fields_with_nowhere_to_land": targets["fields_in_neither_recomputed_on_demand"],
            "it_would_not_qualify": True},
        "what_the_split_would_change": {
            "fields_from_the_core_after_the_recommended_order": after,
            "and_with_the_respiratory_rate": after + 1,
            "fraction": "%d / %d" % (after + 1, denominator),
            "percent": round(100.0 * (after + 1) / denominator, 1)},
        "and_what_it_would_not_change": ("ni la PaCO2 ni el pH ni el trabajo respiratorio: la gasometría del motor "
                                         "heredado en esta familia es el valor que el caso declara y NO se mueve, "
                                         "y el núcleo no la calcula. El dominio seguiría sin estar sostenido"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def the_legacy_gas_does_not_move() -> dict:
    """**El hallazgo que decide el dominio ácido-base: los DOS motores lo tienen inerte, cada uno por su razón.**

    El motor heredado sólo mueve la gasometría en dos familias —`asthma` y `opioid`— y la hemorragia digestiva no
    es una de ellas: devuelve el gas que el caso declara, **igual en todos los minutos**. El núcleo, por su parte,
    se niega a calcularlo porque el perfil de la familia no declara la física ácido-base. De modo que lo que falta
    no es elegir un motor: **ninguno de los dos produce esta parte del paciente**.
    """
    runs = live_encounters()
    rows = {}
    for key, run in runs.items():
        legacy = run["legacy"]
        series = {}
        for field in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l", "lactate_mmol_l", "hemoglobin_g_dl"):
            values = [row[field] for row in legacy.values() if row.get(field) is not None]
            series[field] = {"readings": len(values), "distinct_values": len(set(values)),
                             "first": values[0] if values else None, "last": values[-1] if values else None,
                             "it_never_moves": bool(values) and len(set(values)) == 1}
        rows[key] = series
    return {
        "per_run": rows,
        "the_legacy_engine_only_moves_the_gas_for": ("asthma", "opioid"),
        "read_from": "family_engine.py: `respiratory_failure = state['engine_family'] in {'asthma', 'opioid'}`",
        "the_core_refuses_because": core_computability()[CASES[0]]["respiration_and_acid_base"].get("refusal"),
        "status": PROPOSED,
    }


@functools.lru_cache(maxsize=1)
def haemoglobin_comparison() -> dict:
    """**La hemoglobina de los dos motores, que es la divergencia más grande de las nueve y nadie la había medido.**

    El motor heredado la baja **1,0 g/dL** en dos horas de hemorragia no tratada; el núcleo, **0,1**. No es una
    diferencia de calibración de un coeficiente: es un orden de magnitud, y decide si este dominio puede
    transferirse sin cambiar lo que el residente lee de la gravedad del paciente. Se mide con las sondas del
    adaptador, que son las mismas que el itinerario del relleno usó.
    """
    import types
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    adapter = _adapter()

    def event(kind, minute, action=None, **extra):
        return types.SimpleNamespace(kind=kind, minute=minute, order_id=f"{kind}-{minute}",
                                     action=action or {}, receipt={}, **extra)

    probes = (("untreated", []),
              ("one_unit_of_blood", [event("blood", 5, {"units": 1})]),
              ("two_units_of_blood", [event("blood", 5, {"units": 2})]),
              ("four_units_of_blood", [event("blood", 5, {"units": 2}), event("blood", 20, {"units": 2})]),
              ("one_litre_of_crystalloid", [event("fluid", 5, {"volume_ml": 1000, "units": 1000})]))
    legacy = {key: run["legacy"] for key, run in live_encounters().items()}
    out = {}
    for case in CASES:
        anchors = adapter.anchors(case, "midpoint")
        profile = adapter.profile("midpoint")
        base = list(adapter.writers(case, "midpoint"))
        rows = {}
        for label, mirrored in probes:
            built, gaps = (adapter.interventions(mirrored, None) if mirrored else ((), ()))
            if mirrored and not built:
                rows[label] = {"mapped": False, "gaps": tuple(str(gap) for gap in gaps)}
                continue
            states = integration.run(anchors, base + list(built), LONG_MINUTES, profile).states
            series = [float(dv.blood_haemoglobin(state.blood, anchors, profile)) for state in states]
            rows[label] = {
                "mapped": True,
                "hb_at_arrival": round(series[0], 3), "hb_at_60": round(series[MINUTES], 3),
                "hb_at_120": round(series[-1], 3),
                "change_in_120": round(series[-1] - series[0], 3),
                "as_the_screen_shows_it": (_round_as_shown("hemoglobin_g_dl", series[0]),
                                           _round_as_shown("hemoglobin_g_dl", series[MINUTES]),
                                           _round_as_shown("hemoglobin_g_dl", series[-1])),
                "shed_ml_at_120": round(float(states[-1].blood.shed_ml), 1),
                "circulating_deviation_ml_at_120": round(float(states[-1].blood.volume_ml), 1)}
        legacy_rows = {}
        for arm in ("untreated", "two_units_of_blood", "four_units_of_blood"):
            run = legacy.get(f"{case}|{arm}") or {}
            values = [row["hemoglobin_g_dl"] for row in run.values() if row.get("hemoglobin_g_dl") is not None]
            legacy_rows[arm] = {"readings": len(values), "first": values[0] if values else None,
                                "last": values[-1] if values else None,
                                "change": None if len(values) < 2 else round(values[-1] - values[0], 3)}
        out[case] = {"the_core": rows, "the_legacy_engine": legacy_rows}
    return {
        "per_case": out,
        "the_headline": ("en hemorragia no tratada el motor heredado baja la hemoglobina alrededor de 1,0 g/dL en "
                         "dos horas y el núcleo alrededor de 0,1: un orden de magnitud, no un coeficiente"),
        "why_the_core_moves_it_so_little": ("la hemoglobina del núcleo es una CONCENTRACIÓN: perder sangre entera "
                                            "se lleva contenido y volumen en la misma proporción y deja la "
                                            "concentración donde estaba; lo que la baja es el relleno de plasma, "
                                            "que es lento. Es una decisión de modelado del núcleo, declarada en "
                                            "`clinical_core.derived.blood_haemoglobin`, no un defecto"),
        "and_what_that_opens": ("si el relleno de plasma es la única vía de dilución, la caída de la hemoglobina "
                                "en las dos primeras horas depende enteramente de su constante, que es una "
                                "magnitud provisional: es una decisión clínica y va al paquete docente"),
        "status": PROPOSED,
    }


# == 10 · el itinerario: los ocho pasos por cada uno de los nueve dominios =====================================
#: El impedimento concreto de cada dominio, con su clase. **Concreto quiere decir que se puede comprobar**: un
#: nombre de módulo, un valor de bandera, una excepción, una cifra. «Falta validación clínica» no es un impedimento
#: concreto y no aparece aquí salvo con su objeto nombrado.
def _blocker(name: str) -> dict:
    computes = core_computability()[CASES[0]][name]
    targets = write_targets()["per_domain"][name]
    executed = executed_readers()[name]
    layers = candidate_layers()["per_domain"][name]
    transfer = transferability()["per_domain"][name]
    if name == "arterial_pressure":
        return {"step": "6_que_la_aplicacion_lea_el_resultado",
                "what": ("el único dominio transferido, y sólo en el entorno de desarrollo, sólo en los dos casos "
                         "de GI, sólo bajo la concesión viva y sólo en los minutos que la autoridad comprometió"),
                "class": FACULTY,
                "evidence": f"concesión {routing_state()['the_live_grant']['id']}; "
                            f"COMMON_CORE_RUNTIME_AUTHORITY = {routing_state()['COMMON_CORE_RUNTIME_AUTHORITY']}"}
    if not computes["computes"] and name == "respiration_and_acid_base":
        return {"step": "2_que_calcula_el_nucleo",
                "what": "el núcleo SE NIEGA a calcular la PaCO2 y el pH en esta familia",
                "class": FACULTY,
                "evidence": (f"{computes['refusal']}; el perfil declara "
                             f"{computes.get('the_profile_declares')}. Declarar las ganancias ácido-base de esta "
                             "familia es una decisión docente: hoy sólo las declara una configuración de estudio "
                             "que vive en arneses `test_*`")}
    if not computes["computes"] and name == "definitive_source_control":
        return {"step": "2_que_calcula_el_nucleo",
                "what": "el núcleo certificado no tiene mecanismo de control de la fuente",
                "class": ARCHITECTURE,
                "evidence": (f"los cinco desenlaces están en `{layers['candidate_layer']}`, un paquete de SÓLO "
                             f"desarrollo que el tiempo de ejecución NO alcanza "
                             f"(the_runtime_reaches_it = {layers['the_runtime_reaches_it']}), detrás de la "
                             "compuerta `MRS_PHASE5_GI_SOURCE_CONTROL`, apagada por omisión")}
    if not computes["computes"] and name == "deterioration_recovery_relapse":
        return {"step": "2_que_calcula_el_nucleo",
                "what": "la recuperación y la recaída NO están implementadas en el núcleo",
                "class": CODE,
                "evidence": (f"el deterioro sí es la integración misma; el candidato está en "
                             f"`{layers['candidate_layer']}`, que el tiempo de ejecución NO alcanza "
                             f"(the_runtime_reaches_it = {layers['the_runtime_reaches_it']}), y una carga "
                             "reversible exigiría una constante de tiempo que el núcleo no declara")}
    if not targets["a_write_target_exists_today"]:
        return {"step": "6_que_la_aplicacion_lea_el_resultado",
                "what": "no hay DÓNDE escribir el valor del núcleo",
                "class": ARCHITECTURE,
                "evidence": (f"{list(targets['fields_in_neither_recomputed_on_demand'])} no está en "
                             "`state[\"observable\"]`: `family_engine::_diagnostic` lo recalcula a pedido desde el "
                             "estado oculto, y el único mecanismo de escritura que existe "
                             "(`runtime_authority.AuthoritySite._reassertion`) escribe `observable` y nada más")}
    if not transfer["the_resident_would_see_it_move_in_gi_within_120"]:
        return {"step": "4_su_respuesta_a_las_intervenciones",
                "what": "el residente no vería moverse el valor del núcleo dentro del horizonte publicado",
                "class": FACULTY,
                "evidence": f"minutos de movimiento visible: {transfer['minutes_of_visible_movement_in_gi_within_120']}"}
    return {"step": "6_que_la_aplicacion_lea_el_resultado",
            "what": "falta la concesión que nombre este dominio, y antes de ella la certificación del linaje",
            "class": FACULTY,
            "evidence": (f"la concesión viva cubre {routing_state()['the_live_grant']['domain']} y ninguna nombra "
                         f"este dominio; de los {executed['executed_sites']} lectores que un encuentro ejecuta, "
                         f"{len(executed['sealed_among_them'])} están en módulos sellados")}


@functools.lru_cache(maxsize=1)
def itinerary() -> dict:
    """**La matriz: los nueve dominios por los ocho pasos, con el impedimento concreto de cada uno.**

    Cada paso vale `True`, `False` o `None` (no medible en este dominio), y nunca una palabra. El impedimento es
    **uno** por dominio: el primero que impide avanzar, porque enumerar los ocho que faltan detrás de él no ayuda a
    decidir nada.
    """
    computes, arrival = core_computability(), arrival_in_gi()
    transfer = transferability()["per_domain"]
    targets, executed = write_targets()["per_domain"], executed_readers()
    rows = {}
    for name, domain in DOMAINS.items():
        has_pair = name in COMPARABLE_PAIRS
        rows[name] = {
            "mandate_name": domain["mandate_name"],
            "1_su_fuente_actual": {"met": True, "how": domain["legacy_site"]},
            "2_que_calcula_el_nucleo": {
                "met": all(computes[case][name]["computes"] for case in CASES),
                "how": domain["core_where"],
                "refusal": computes[CASES[0]][name].get("refusal")},
            "3_sus_condiciones_iniciales": {
                "met": arrival[CASES[0]][name]["arrival_is_exact"] if arrival[CASES[0]][name][
                    "arrival_is_exact"] is None else all(
                    arrival[case][name]["arrival_is_exact"] for case in CASES),
                "how": ("el arribo del núcleo, redondeado como la pantalla lo muestra, es el que el caso declara "
                        "en los dos pacientes" if transfer[name]["arrival_is_exact_in_the_two_gi_cases"]
                        else "no hay una cantidad de llegada que comparar en este dominio"),
                "and_it_is_a_copy_not_a_derivation": arrival_is_anchored_or_derived()["per_domain"][name][
                    "the_arrival_is_a_copy_of_the_case_anchor"]},
            "4_su_respuesta_a_las_intervenciones": {
                "met": (None if not has_pair else transfer[name][
                    "the_resident_would_see_it_move_in_gi_within_120"]),
                "how": ("la dirección se mide sobre los cuatro brazos; la magnitud NO está decidida en ninguno de "
                        "los nueve dominios" if has_pair else
                        "no hay par (campo vivo, cantidad del núcleo) que comparar")},
            "5_su_consistencia_con_los_demas_observables": {
                "met": None,
                "how": ("los once invariantes de `development_trajectory.py` ya publicados dan 0 violaciones y "
                        "cubren los mecanismos comunes; esta capa NO los vuelve a correr y no los extiende a los "
                        "dominios que el núcleo no publica")},
            "6_que_la_aplicacion_lea_el_resultado": {
                "met": bool(domain["transferred_today"]),
                "readers_consuming_a_common_result": 0,
                "a_write_target_exists_today": targets[name]["a_write_target_exists_today"],
                "executed_reader_sites": executed[name]["executed_sites"],
                "all_of_them_sealed": executed[name]["all_of_them_are_sealed"]},
            "7_ausencia_de_doble_autoridad": {
                "met": True,
                "how": ("impedida por estructura: ninguna concesión nombra este dominio y, donde hay vista, su "
                        "compuerta de escritura se niega; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`")
                if not domain["transferred_today"] else
                       ("resuelta por la transacción de turno de la autoridad: el motor heredado vuelve a leer el "
                        "mismo número que la autoridad escribió")},
            "8_el_retiro_de_la_implementacion_heredada": {
                "met": False,
                "how": "ningún mecanismo heredado de esta familia se ha retirado: la cuenta es 0 de 9",
                "criterion_is_written": name == "perfusion_and_capillary_refill"},
            "the_blocker": _blocker(name),
        }
    return {
        "per_domain": rows,
        "the_eight_steps": THE_EIGHT_STEPS,
        "domains_that_pass_step_6": tuple(name for name in THE_NINE
                                          if rows[name]["6_que_la_aplicacion_lea_el_resultado"]["met"]),
        "domains_that_pass_step_2": tuple(name for name in THE_NINE
                                          if rows[name]["2_que_calcula_el_nucleo"]["met"]),
        "mechanisms_retired": 0,
        "by_blocker_class": {cls: tuple(name for name in THE_NINE if rows[name]["the_blocker"]["class"] == cls)
                             for cls in (CERTIFICATION, FACULTY, ARCHITECTURE, CODE)},
        "status": PROPOSED,
    }


# == 11 · el paquete docente único, agrupado por la decisión que cada trayectoria resuelve =====================
#: Las decisiones clínicas abiertas de la hemorragia digestiva, con su estado tal como el registro único lo deja.
#: **No se reescribe ninguna**: se citan por su identificador y se les asigna la trayectoria que las resuelve.
OPEN_DECISIONS = {
    "C-D0": "la severidad de llegada de los dos casos (resuelta experimentalmente; falta aprobar la posición)",
    "C-D1": "la frecuencia cardíaca (resuelta experimentalmente; falta aprobar la deuda de llegada)",
    "C-D2": "la frecuencia respiratoria (resuelta experimentalmente; falta la fracción de taquipnea por acidemia)",
    "C-D3": "la saturación (RESUELTO_EFECTIVAMENTE: sólo confirmación)",
    "C-D4": "la consciencia: cuál de las tres lecturas lee el encuentro",
    "C-D5": "la perfusión: la respuesta del GASTO a precarga frente a poscarga, no la ganancia del relleno",
    "C-D6": "el control definitivo de la fuente, y la puerta de gastroenterología nunca revisada",
    "C-D7": "que la pérdida de sangre no dependa de la presión",
    "C-D8": "el invariante heredado que compara dos unidades distintas",
    "C-L1": "las tres limitaciones clínicas abiertas, con `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` a la cabeza",
    "TR-1": "si se abre una sucesión declarada para enrutar los lectores sellados, o se renuncia",
    "TR-2": "si la compuerta de recuperación del estado mental se aísla antes de transferir el relleno",
    "TR-3": "si se concede el relleno capilar como dominio de autoridad de desarrollo",
}
#: Las decisiones que ESTA medición añade, numeradas aparte para que se vea qué es nuevo.
NEW_DECISIONS = {
    "GI-D1": ("la caída de la hemoglobina: el motor heredado la baja 1,0 g/dL en dos horas sin tratar y el núcleo "
              "0,1, porque en el núcleo es una concentración y sólo el relleno de plasma la diluye. ¿Cuál es la "
              "caída clínicamente correcta en las dos primeras horas?"),
    "GI-D2": ("la ganancia por unidad de glóbulos: el núcleo sube la hemoglobina ~0,94 g/dL por unidad y el motor "
              "heredado ~0,05 (0,1 g/dL por dos unidades, 1,3 por cuatro). Los dos no pueden ser correctos"),
    "GI-D3": ("el equilibrio ácido-base de esta familia: el gas del motor heredado NO se mueve en ningún minuto de "
              "ningún brazo, y el núcleo se niega a calcularlo porque el perfil no declara las ganancias. "
              "¿Se declaran para la hemorragia digestiva, o se declara la limitación?"),
    "GI-D4": ("el lactato: el núcleo lo mueve +0,05 mmol/L en 60 minutos —invisible al decimal que la pantalla "
              "muestra— y el heredado +0,7. ¿Es el lactato del núcleo demasiado lento, o es el del heredado "
              "demasiado rápido?"),
    "GI-D5": ("dónde aterriza un valor de laboratorio del núcleo: hoy el laboratorio se recalcula a pedido desde el "
              "estado oculto de la familia y ninguna autoridad escribe ahí. Es arquitectura, no clínica, y "
              "condiciona a la hemoglobina, al lactato y al gas a la vez"),
}


@functools.lru_cache(maxsize=1)
def faculty_package() -> dict:
    """**El paquete docente único: las trayectorias agrupadas POR LA DECISIÓN que cada una permite resolver.**

    Agrupar por dominio habría reproducido justo lo que el mandato pide evitar —revisarlas una por una durante el
    desarrollo—, porque una misma trayectoria contesta a varias decisiones y una misma decisión necesita varias
    trayectorias. El criterio de agrupación es, por tanto, la decisión.

    **NINGUNA PERSONA DOCENTE HA REVISADO NINGUNA DE ESTAS TRAYECTORIAS.** El paquete no está cableado a ninguna
    pantalla y esta capa no lo cablea.
    """
    hb = haemoglobin_comparison()
    gas = the_legacy_gas_does_not_move()
    divergence = engine_divergence()
    groups = [
        {"group": "A · la gravedad que el residente lee del laboratorio",
         "resolves": ("GI-D1", "GI-D2", "GI-D4", "C-D0"),
         "trajectories": tuple(f"{case}|{arm}" for case in CASES
                               for arm in ("untreated", "two_units_of_blood", "four_units_of_blood")),
         "what_each_one_shows": ("la hemoglobina y el lactato de los dos motores sobre el mismo encuentro, con los "
                                 "exámenes pedidos de verdad cada veinte minutos"),
         "the_numbers_that_make_the_decision": {
             "legacy_hb_change_untreated_120": hb["per_case"][CASES[0]]["the_legacy_engine"]["untreated"]["change"],
             "core_hb_change_untreated_120": hb["per_case"][CASES[0]]["the_core"]["untreated"]["change_in_120"],
             "core_hb_change_per_unit": round(
                 hb["per_case"][CASES[0]]["the_core"]["one_unit_of_blood"]["change_in_120"], 3),
             "legacy_hb_change_two_units": hb["per_case"][CASES[0]]["the_legacy_engine"][
                 "two_units_of_blood"]["change"]},
         "one_question": ("¿cuánto debe bajar la hemoglobina en dos horas de hemorragia activa no tratada, y cuánto "
                          "debe subirla una unidad de glóbulos?")},
        {"group": "B · el equilibrio ácido-base, que hoy no existe en esta familia",
         "resolves": ("GI-D3", "C-D2", "C-D3"),
         "trajectories": tuple(f"{case}|untreated" for case in CASES),
         "what_each_one_shows": ("el pH, la PaCO2 y el bicarbonato pedidos cada veinte minutos durante dos horas de "
                                 "deterioro, junto al lactato que sí sube"),
         "the_numbers_that_make_the_decision": {
             "distinct_ph_values_in_120_minutes": gas["per_run"][f"{CASES[0]}|untreated"]["ph"]["distinct_values"],
             "ph_first_and_last": (gas["per_run"][f"{CASES[0]}|untreated"]["ph"]["first"],
                                   gas["per_run"][f"{CASES[0]}|untreated"]["ph"]["last"]),
             "the_families_where_the_legacy_engine_moves_the_gas": gas[
                 "the_legacy_engine_only_moves_the_gas_for"]},
         "one_question": ("¿se declaran las ganancias ácido-base para la hemorragia digestiva —y entonces el pH se "
                          "mueve con el lactato— o se declara la limitación de que esta familia no enseña "
                          "gasometría?")},
        {"group": "C · la consciencia, con las tres lecturas a la vista",
         "resolves": ("C-D4", "C-L1", "TR-2"),
         "trajectories": tuple(f"{case}|{arm}" for case in CASES for arm in ("untreated", "norepinephrine_only")),
         "what_each_one_shows": ("la palabra que la sala muestra y el nivel que el núcleo calcula, minuto a minuto, "
                                 "en el brazo donde el vasopresor sube la presión y el núcleo empeora"),
         "the_numbers_that_make_the_decision": {
             "minutes_they_disagree_untreated_57m": divergence[f"{CASES[0]}|untreated"][
                 "consciousness"]["minutes_they_disagree_about_alertness"],
             "minutes_they_disagree_vasopressor_57m": divergence[f"{CASES[0]}|norepinephrine_only"][
                 "consciousness"]["minutes_they_disagree_about_alertness"],
             "legacy_words_seen_vasopressor": divergence[f"{CASES[0]}|norepinephrine_only"][
                 "consciousness"]["legacy_words_seen"],
             "core_levels_seen_vasopressor": divergence[f"{CASES[0]}|norepinephrine_only"][
                 "consciousness"]["core_levels_seen"],
             "the_72f_never_moves": divergence[f"{CASES[1]}|untreated"]["consciousness"][
                 "core_levels_seen"]},
         "one_question": ("¿qué lectura del estado mental lee el encuentro, y qué pasa con ella bajo soporte "
                          "vasoconstrictor?")},
        {"group": "D · la perfusión y el gasto, que es la decisión de la bomba y no la del relleno",
         "resolves": ("C-D5", "TR-3"),
         "trajectories": tuple(f"{case}|{arm}" for case in CASES
                               for arm in ("two_units_of_blood", "norepinephrine_only")),
         "what_each_one_shows": ("el relleno capilar de los dos motores en el brazo que transfunde y en el que sólo "
                                 "sube la presión, que es donde el signo del núcleo es su mejor acierto"),
         "the_numbers_that_make_the_decision": {
             "worst_gap_two_units_57m": divergence[f"{CASES[0]}|two_units_of_blood"][
                 "perfusion_and_capillary_refill"]["per_pair"]["crt<-crt_s"]["worst_gap"],
             "worst_gap_vasopressor_57m": divergence[f"{CASES[0]}|norepinephrine_only"][
                 "perfusion_and_capillary_refill"]["per_pair"]["crt<-crt_s"]["worst_gap"]},
         "one_question": ("¿se corrige la respuesta del GASTO a precarga frente a poscarga, que es lo que C-D5 "
                          "recomienda, o se escala la ganancia del relleno, que C-D5 descarta?")},
        {"group": "E · el control de la fuente y lo que viene después de él",
         "resolves": ("C-D6", "C-D7"),
         "trajectories": ("los cinco desenlaces ya implementados en el paquete de sólo desarrollo, que ninguna "
                          "pantalla alcanza: fallido · resangrado · parcial · repetición · exitoso",),
         "what_each_one_shows": ("qué pasa después del control definitivo, que es donde vive la mitad del "
                                 "razonamiento de manejo y donde hoy el encuentro termina en la frontera"),
         "the_numbers_that_make_the_decision": {
             "the_runtime_reaches_the_layer": candidate_layers()["per_domain"][
                 "definitive_source_control"]["the_runtime_reaches_it"],
             "the_gate": "MRS_PHASE5_GI_SOURCE_CONTROL, apagada por omisión",
             "the_door_never_reviewed": ("la solicitud de control definitivo es alcanzable hoy en la página viva "
                                         "por la interconsulta de gastroenterología y nunca fue revisada")},
         "one_question": "¿se cablea el rediseño, y se revisa antes la puerta de gastroenterología?"},
        {"group": "G · la frecuencia cardíaca, que es el dominio que el orden pone a continuación",
         "resolves": ("C-D1",),
         "trajectories": tuple(f"{case}|{arm}" for case in CASES
                               for arm in ("untreated", "two_units_of_blood", "four_units_of_blood")),
         "what_each_one_shows": ("la frecuencia de los dos motores sobre el mismo encuentro, en el brazo que "
                                 "deteriora y en los dos que reaniman, que es donde se ve si el núcleo la baja"),
         "the_numbers_that_make_the_decision": {
             "legacy_span_untreated_57m": divergence[f"{CASES[0]}|untreated"]["heart_rate"][
                 "per_pair"]["hr<-pulse_rate_bpm"]["legacy_span"],
             "core_span_untreated_57m": divergence[f"{CASES[0]}|untreated"]["heart_rate"][
                 "per_pair"]["hr<-pulse_rate_bpm"]["core_span"],
             "worst_gap_two_units_57m": divergence[f"{CASES[0]}|two_units_of_blood"]["heart_rate"][
                 "per_pair"]["hr<-pulse_rate_bpm"]["worst_gap"],
             "the_arrival_is_a_copy_not_a_derivation": arrival_is_anchored_or_derived()["per_domain"][
                 "heart_rate"]["the_arrival_is_a_copy_of_the_case_anchor"],
             "and_the_bank_wide_arrival_fails": transferability()["per_domain"]["heart_rate"][
                 "the_worst_bank_arrival_jump"]},
         "one_question": ("¿se aprueba la deuda de llegada que reproduce los 124 y los 112 /min, sabiendo que el "
                          "núcleo arranca copiando el ancla del caso y que al transfundir no baja la frecuencia "
                          "como la sala la baja?")},
        {"group": "F · lo que es arquitectura y no clínica, y aun así hay que decidirlo",
         "resolves": ("GI-D5", "TR-1", "C-D8"),
         "trajectories": ("ninguna: estas tres se deciden sobre la medición, no sobre una trayectoria",),
         "what_each_one_shows": ("dónde aterrizaría un valor del núcleo que no vive en `state[\"observable\"]`, "
                                 "y si se abre una sucesión declarada para los lectores sellados"),
         "the_numbers_that_make_the_decision": {
             "domains_with_no_write_target": tuple(
                 name for name, row in write_targets()["per_domain"].items()
                 if not row["a_write_target_exists_today"]),
             "domains_whose_executed_readers_are_all_sealed": remaining_legacy_dependencies()[
                 "domains_whose_executed_readers_are_all_sealed"]},
         "one_question": ("¿se añade un sitio de escritura para los valores de laboratorio, o los tres dominios de "
                          "laboratorio quedan declarados como no transferibles en esta etapa?")},
    ]
    covered = sorted({key for group in groups for key in group["resolves"]})
    return {
        "groups": tuple(groups),
        "open_decisions_it_covers": tuple(covered),
        "open_decisions_it_does_not_cover": tuple(
            key for key in sorted(set(OPEN_DECISIONS) | set(NEW_DECISIONS)) if key not in covered),
        "distinct_trajectories": len({name for group in groups for name in group["trajectories"]
                                      if "|" in name}),
        "no_faculty_member_has_reviewed_any_of_these": True,
        "it_is_not_wired_to_any_screen": True,
        "why_grouped_by_decision": ("agrupar por dominio reproduce lo que el mandato pide evitar: una misma "
                                    "trayectoria contesta a varias decisiones y una misma decisión necesita "
                                    "varias trayectorias"),
        "status": PROPOSED,
    }


# == 12 · paso 5 · qué invariante publicado protege a cada dominio, y cuáles no tienen ninguno =================
#: Qué invariante de los once ya publicados protege a cada dominio. **No se escribe ninguno nuevo y no se vuelve a
#: correr ninguno**: la pregunta de esta capa es de cobertura, y la medición de 0 violaciones sobre las veinte
#: trayectorias ya está publicada. Los nombres se comprueban contra `development_trajectory.CHECK_NAMES`.
INVARIANT_COVER = {
    "arterial_pressure": ("one_source_for_each_variable", "cross_engine_divergence"),
    "perfusion_and_capillary_refill": ("perfusion_follows_output_not_pressure",),
    "heart_rate": (),
    "volume_and_haemoglobin": ("haemoglobin_follows_red_cells_and_volume", "loss_is_not_undone"),
    "lactate": ("debt_follows_delivery",),
    "respiration_and_acid_base": (),
    "consciousness": ("consciousness_follows_a_mechanism",),
    "definitive_source_control": ("source_control_is_recorded",),
    "deterioration_recovery_relapse": ("no_effect_before_its_cause",),
}


@functools.lru_cache(maxsize=1)
def invariant_coverage() -> dict:
    """**Qué dominios no tienen ningún invariante propio.** Es la mitad de cobertura del paso 5."""
    import development_trajectory as dt
    names = set(dt.CHECK_NAMES)
    rows = {}
    for name in THE_NINE:
        declared = INVARIANT_COVER[name]
        rows[name] = {"invariants": declared, "count": len(declared),
                      "every_name_exists": all(invariant in names for invariant in declared),
                      "unknown_names": tuple(invariant for invariant in declared if invariant not in names)}
    uncovered = tuple(name for name in THE_NINE if not rows[name]["invariants"])
    used = {invariant for declared in INVARIANT_COVER.values() for invariant in declared}
    return {
        "per_domain": rows,
        "published_invariants": tuple(sorted(names)),
        "domains_with_no_invariant_of_their_own": uncovered,
        "published_invariants_no_domain_of_the_nine_claims": tuple(sorted(names - used)),
        "what_is_not_redone": ("las 0 violaciones sobre las veinte trayectorias de la etapa 3B están publicadas y "
                               "no se vuelven a correr aquí: esta medición es de COBERTURA, que es otra pregunta"),
        "and_what_it_finds": ("la frecuencia cardíaca y el equilibrio ácido-base no tienen ningún invariante "
                              "propio: el paso 5 de esos dos dominios no está medido por nada"),
        "status": PROPOSED,
    }


# == 13 · las capas transitorias, con su mecanismo de destino y su criterio verificable de retiro ==============
#: Inventario de las capas transitorias que hoy existen para la hemorragia digestiva. Cada una con: dónde vive, su
#: interruptor, su **mecanismo de destino** (qué la sustituye) y su **criterio verificable de retiro** (qué habría
#: que demostrar para borrarla). Donde el repositorio ya lo tiene escrito, se cita; donde no, **se escribe aquí**;
#: donde no hay destino, se dice.
TRANSITIONAL_LAYERS = {
    "physiology_view": {
        "what": "la vista explícita del dominio de presión: cada lector pide el valor PARA SÍ",
        "switch": "MRS_PHASE4_PRESSURE_VIEW (y MRS_PHASE5_PROVENANCE_MARK para la marca de procedencia)",
        "destination": ("desaparece cuando el dominio es del núcleo y ninguna pantalla conserva la ruta heredada: "
                        "su función es dar a cada lector un punto de paso mientras hay dos motores"),
        "retirement_criterion": ("`UNROUTED_DOMAIN_READERS_REMAIN` es `False`, `COMMON_VIEW_READERS` cubre todos "
                                 "los lectores enrutados, y el número que la pantalla muestra es el mismo en todos "
                                 "los minutos de los brazos declarados con la vista puesta y quitada"),
        "criterion_is_written_in_the_repository": False,
    },
    "perfusion_view": {
        "what": "la vista explícita del dominio de perfusión, con su compuerta de escritura de seis motivos",
        "switch": "MRS_PHASE8_PERFUSION_VIEW",
        "destination": "la misma que la de presión",
        "retirement_criterion": "`perfusion_view.RETIREMENT_CONDITION`, ya escrita y con sus dos igualdades",
        "criterion_is_written_in_the_repository": True,
    },
    "observable_view": {
        "what": "la vista explícita del estado mental, con sus bloqueadores de campo vivo",
        "switch": "ninguno propio: la superposición depende de la autoridad",
        "destination": ("se retira con la decisión C-D4, cuando el encuentro lea UNA sola lectura del estado "
                        "mental y las otras queden como registro"),
        "retirement_criterion": ("`live_field_mapping_blockers` es el conjunto vacío y una sola lectura queda "
                                 "declarada como la del encuentro, con las otras dos conservadas en el registro"),
        "criterion_is_written_in_the_repository": False,
    },
    "runtime_pressure_snapshot y las concesiones V1..V11": {
        "what": "la instantánea de parámetros de desarrollo que la autoridad viva ejecuta, y su linaje de concesiones",
        "switch": "la concesión versionada, que ninguna bandera sola abre",
        "destination": ("una calibración clínica aprobada dentro del perfil del núcleo, en lugar de una "
                        "instantánea de desarrollo leída desde la capa de la Fase 3"),
        "retirement_criterion": ("el perfil comprometido del núcleo produce los mismos números que la instantánea "
                                 "en los dos casos y en todos los minutos, de modo que `apply_profile` sea la "
                                 "identidad; y una decisión docente declara la calibración aprobada"),
        "criterion_is_written_in_the_repository": False,
    },
    "runtime_tone_support": {
        "what": ("el mapeo de desarrollo del soporte vasoconstrictor y el escritor de norepinefrina, una subclase "
                 "del escritor del núcleo que vive en la capa de la Fase 3"),
        "switch": "ningún adaptador registrado lo declara",
        "destination": "el escritor propio de la Enmienda 3, declarado por el adaptador de la familia",
        "retirement_criterion": ("el adaptador registrado declara el escritor del núcleo y la subclase deja de "
                                 "tener lectores: medido, 0 importaciones desde cualquier módulo que el tiempo de "
                                 "ejecución alcance"),
        "criterion_is_written_in_the_repository": False,
    },
    "runtime_respiratory_view": {
        "what": "la publicación de las diez cantidades respiratorias, PaCO2 y pH incluidos",
        "switch": "ninguno: el tiempo de ejecución NO alcanza este módulo",
        "destination": "la vista `Derived` del núcleo lleva la PaCO2 y el pH, lo que exige una Enmienda del linaje",
        "retirement_criterion": ("`clinical_core.derived.Derived` publica `paco2` y `ph`, la Enmienda que los añade "
                                 "está CERTIFICADA, y esta capa queda sin lectores"),
        "criterion_is_written_in_the_repository": False,
    },
    "phase6_mechanisms": {
        "what": ("los mecanismos candidatos ejecutables: déficit de llegada, hemorragia, balance intravascular, "
                 "lactato, consciencia, recuperación de la consciencia, control de la fuente obstruida, colapso, "
                 "bradicardia, excitabilidad de membrana, hemorragia torácica"),
        "switch": "cada mecanismo el suyo, todos apagados por omisión; el paquete es de SÓLO desarrollo",
        "destination": ("una Enmienda del núcleo por mecanismo promovido, con su certificación técnica sobre "
                        "candidato inmutable"),
        "retirement_criterion": ("el mecanismo está dentro de una Enmienda CERTIFICADA, el perfil de la familia lo "
                                 "declara, y la reversión de sus inserciones se prueba byte a byte, como ya se hace "
                                 "con las Enmiendas 6 y 7"),
        "criterion_is_written_in_the_repository": False,
    },
    "phase5_families": {
        "what": "los estudios por familia y los censos de familia candidata",
        "switch": "paquete de SÓLO desarrollo",
        "destination": "un adaptador registrado por familia, con sus escritores y su perfil",
        "retirement_criterion": ("la familia tiene adaptador registrado con `live` declarado y el estudio deja de "
                                 "tener lectores fuera de las pruebas"),
        "criterion_is_written_in_the_repository": False,
    },
    "la configuración de estudio de la llegada declarada": {
        "what": ("la severidad de llegada, el déficit de volumen, la reserva cronotrópica, los insumos "
                 "respiratorios, la vía ácido-base, la consciencia sistémica y el lector del tono, armados en "
                 "arneses `test_*` (`test_gi_volume_deficit`, `test_gi_acid_base_candidate`, "
                 "`test_gi_consciousness_candidate`, `test_gi_consciousness_response`)"),
        "switch": "ninguno: no es alcanzable desde el tiempo de ejecución porque son módulos `test_*`",
        "destination": "el perfil y las anclas del adaptador registrado de la familia",
        "retirement_criterion": ("el adaptador registrado produce, para los dos casos, la misma llegada y la misma "
                                 "cinética que la configuración de estudio, de modo que el estudio pueda construir "
                                 "su perfil llamando al adaptador y no declarando campos; y una decisión docente "
                                 "aprueba la posición dentro de la región candidata"),
        "criterion_is_written_in_the_repository": False,
        "note": ("**es la capa transitoria más importante y la menos visible**: cinco de las seis decisiones "
                 "clínicas de GI están «resueltas experimentalmente» AQUÍ, y nada que el residente pueda ver lo "
                 "lee"),
    },
    "gi_pilot y gi_pilot_ui": {
        "what": "el piloto controlado de desarrollo",
        "switch": "MRS_PHASE3_GI_PILOT, apagada por omisión",
        "destination": "ninguno declarado: el piloto está POSPUESTO por decisión docente, no en curso",
        "retirement_criterion": ("no corresponde: no es una capa de tránsito hacia el núcleo, es un entorno de "
                                 "evaluación. Se incluye para que el inventario no parezca incompleto"),
        "criterion_is_written_in_the_repository": False,
    },
}


@functools.lru_cache(maxsize=1)
def transitional_layers() -> dict:
    """**El inventario de capas transitorias, con lo que el punto 7 exige de cada una.**

    Se comprueba lo que se puede comprobar: que el módulo existe, si el tiempo de ejecución lo alcanza, y si su
    criterio de retiro está escrito en el repositorio o sólo aquí.
    """
    import pathlib
    import test_shadow_core_isolation as isolation
    root = pathlib.Path(__file__).resolve().parent
    reachable = isolation._reachable(isolation.RUNTIME_ROOTS)
    rows = {}
    for name, layer in TRANSITIONAL_LAYERS.items():
        head = name.split(" ")[0]
        exists = (root / f"{head}.py").exists() or (root / head / "__init__.py").exists()
        rows[name] = dict(layer)
        rows[name]["module_exists"] = exists
        rows[name]["the_runtime_reaches_it"] = (head in reachable) if exists else None
        rows[name]["has_a_destination"] = "ninguno" not in layer["destination"][:10]
    written = tuple(name for name, row in rows.items() if row["criterion_is_written_in_the_repository"])
    return {
        "per_layer": rows,
        "layers": len(rows),
        "criteria_already_written_in_the_repository": written,
        "criteria_written_here_for_the_first_time": tuple(
            name for name, row in rows.items() if not row["criterion_is_written_in_the_repository"]
            and row["has_a_destination"]),
        "layers_with_no_destination": tuple(name for name, row in rows.items() if not row["has_a_destination"]),
        "the_rule_this_answers": ("punto 7 del mandato anterior: toda capa transitoria debe tener un mecanismo de "
                                  "destino y un criterio verificable de retiro"),
        "status": PROPOSED,
    }


# == 14 · los cinco indicadores del punto 1, en un solo sitio ==================================================
@functools.lru_cache(maxsize=1)
def the_five_indicators() -> dict:
    """**Los cinco indicadores que el punto 1 del mandato nombra, cada uno con su número y su matiz.**

    Se publican con el matiz al lado a propósito: «un dominio con autoridad efectiva» es 1, pero esa autoridad es
    de desarrollo, de dos casos, de tres campos y de los minutos que comprometió. Dar el 1 sin el matiz sería
    exactamente optimizar el porcentaje.
    """
    sustained = entirely_sustained()
    routing = routing_state()
    legacy = remaining_legacy_dependencies()
    steps = itinerary()
    return {
        "1_patients_wholly_sustained_by_the_core": {
            "count": 0,
            "of": len(CASES),
            "nuance": ("ninguno: bajo la concesión de desarrollo vienen del núcleo 3 de los 17 campos que el "
                       "residente ve, y sólo en los minutos que la autoridad comprometió")},
        "2_domains_with_effective_authority": {
            "count": len(steps["domains_that_pass_step_6"]),
            "of": len(THE_NINE),
            "which": steps["domains_that_pass_step_6"],
            "nuance": ("autoridad de DESARROLLO, en dos casos de una familia, sobre tres campos, bajo una "
                       "concesión versionada y con `COMMON_CORE_RUNTIME_AUTHORITY` en `False`")},
        "3_legacy_mechanisms_substituted_and_retired": {
            "count": steps["mechanisms_retired"],
            "nuance": ("cero. El mecanismo heredado de la presión sigue entero: la autoridad escribe encima de su "
                       "refresco, no lo sustituye, y por eso un encuentro sin autoridad vuelve a verlo")},
        "4_readers_consuming_a_core_result": {
            "readers_routed_through_an_explicit_view": routing["routed_readers_in_total"],
            "readers_allowed_the_common_value": routing["readers_consuming_a_common_result"],
            "nuance": ("18 lectores piden el valor por una vista y **0** tienen permitido recibir el del núcleo: "
                       "las vistas devuelven siempre el valor heredado. El único camino por el que un valor del "
                       "núcleo llega al residente es la escritura de la autoridad en el campo vivo")},
        "5_remaining_legacy_dependencies": {
            "distinct_executed_reader_sites": legacy["the_union"]["distinct_executed_reader_sites"],
            "of_those_sealed": legacy["the_union"]["of_those_sealed"],
            "reader_sites_the_census_sees_per_domain": {
                name: legacy["per_domain"][name]["reader_sites_the_census_sees"] for name in THE_NINE},
            "domains_whose_executed_readers_are_all_sealed": legacy[
                "domains_whose_executed_readers_are_all_sealed"],
            "nuance": ("el censo ve cientos de sitios y un encuentro ejecuta unas pocas decenas: las dos cuentas "
                       "miden cosas distintas y se publican aparte")},
        "the_fraction_the_resident_would_see": {
            "today_by_default": sustained["stages"][0]["fraction_by_default"],
            "today_under_the_published_development_grant": sustained["stages"][0]["fraction_under_the_grant"],
            "after_the_whole_recommended_order": sustained["after_the_whole_recommended_order"]["fraction"],
            "percent_after_the_whole_recommended_order": sustained["after_the_whole_recommended_order"]["percent"]},
        "status": PROPOSED,
    }


def problems() -> list:
    """Defectos de este análisis, para que no se declare sano sin comprobarlo."""
    found = []
    if len(THE_NINE) != 9:
        found.append(f"los dominios del punto 6 son nueve y aquí hay {len(THE_NINE)}")
    if not transferability()["the_control"]["it_passes_every_gate"]:
        found.append("el criterio no elegiría al único dominio transferido: no sirve para elegir")
    for scope in ("scoped_to_this_family", "scoped_to_the_whole_bank"):
        if not the_order()[scope]["the_control_passes_every_gate"]:
            found.append(f"el control falla en el alcance {scope}")
    for case in CASES:
        for name in THE_NINE:
            if name not in core_computability()[case]:
                found.append(f"falta el dominio {name} en la medición de {case}")
    coverage = invariant_coverage()
    for name, row in coverage["per_domain"].items():
        if row["unknown_names"]:
            found.append(f"{name}: invariantes que no existen {row['unknown_names']}")
    if routing_state()["COMMON_CORE_RUNTIME_AUTHORITY"]:
        found.append("COMMON_CORE_RUNTIME_AUTHORITY no está en False: esta capa no debe tocarla")
    package = faculty_package()
    if not package["no_faculty_member_has_reviewed_any_of_these"]:
        found.append("el paquete docente se declara revisado y no lo está")
    uncovered = package["open_decisions_it_does_not_cover"]
    if uncovered:
        found.append(f"decisiones abiertas que el paquete no cubre: {uncovered}")
    return found


def what_this_does_not_do() -> tuple:
    return (
        "no transfiere ningún dominio: no abre concesión, no toca `COMMON_VIEW_READERS` ni ninguna bandera",
        "no escribe fisiología: no añade ni cambia un mecanismo, un coeficiente o un corte",
        "no elige ni calibra ningún parámetro, y declara de dónde copia cada redondeo",
        "no cablea el paquete docente a ninguna pantalla y no declara revisada ninguna trayectoria",
        "no edita `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, `app.py`, "
        "`perfusion_view/`, las concesiones, las instantáneas ni ningún registro sellado",
        "no repara el defecto del motor heredado que halló de paso («order a complete blood count» no produce "
        "ningún resultado en esta familia): está en un módulo sellado y se declara",
        "no vuelve a medir la frecuencia cardíaca de llegada del banco ni a correr los once invariantes "
        "publicados: mide su cobertura, que es otra pregunta",
        "no llama a ninguna IA y no toca la red",
        "no inicia el piloto y no cambia ninguna puntuación",
    )
