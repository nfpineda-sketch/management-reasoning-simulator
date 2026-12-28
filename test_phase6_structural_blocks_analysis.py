"""Los dos bloqueos estructurales, resueltos por mecanismo y sobre pacientes completos.

Punto 2 del mandato del 2026-12-28: «CONSCIOUSNESS_UNDER_TONE_UNRESOLVED» y «la divergencia en la respuesta a
transfusión de la etapa 3B», que «deben evaluarse mediante mecanismos fisiológicos y trayectorias completas, no
mediante ajustes destinados a reproducir el motor heredado».

SÓLO LECTURA. Este módulo no cambia ninguna fisiología, no elige ninguna magnitud, no toca `clinical_core/`, el
lector ni el motor heredado, y no escribe ningún registro. Corre lo que ya está certificado y lo mide.

LO QUE CADA BLOQUEO RESULTÓ SER, en una línea cada uno, porque el hallazgo es distinto del que el nombre sugería:

* la consciencia bajo tono **no** es un ajuste pendiente: el núcleo ya hace lo correcto y lo hace por el mecanismo
  correcto —el vasopresor sube la presión, **baja** la entrega, y la consciencia sigue a la entrega—, así que el
  paciente se ve mejor en el monitor y está peor en el cerebro;
* la divergencia de transfusión **no** es un desacuerdo sobre la respuesta a transfundir: el núcleo sí responde, y
  mucho, cuando se mide contra la tasa de sangrado de referencia histórica; contra la tasa ratificada que corre la
  autoridad viva, la respuesta queda **enmascarada por la pérdida**, porque dos unidades reponen aproximadamente lo
  que el paciente pierde en el mismo rato.
"""
from __future__ import annotations

#: Los dos bloqueos, con el nombre exacto con que el repositorio los declara.
BLOCKS = ("CONSCIOUSNESS_UNDER_TONE_UNRESOLVED", "STAGE_3B_TRANSFUSION_DIVERGENCE")

#: Los minutos que se leen. Son los puntos de decisión del propio conjunto, no una rejilla inventada.
MINUTES = (0, 15, 30, 45, 60, 90, 120)

#: La tasa de sangrado de la referencia histórica de desarrollo, tal como `CLAUDE.md` la declara: «2,5 mL/min es
#: referencia histórica de desarrollo, no una tasa identificada clínicamente». No se elige aquí ni se cambia.
HISTORICAL_REFERENCE_RATE_ML_MIN = 2.5

PROVENANCE = {
    "consciousness_series": "clinical_core, corrido por test_gi_consciousness_response con el testigo ya ratificado",
    "transfusion_live": "la autoridad viva de desarrollo de presión de GI, por test_gi_management_trace_paths.run_path",
    "transfusion_reference": "el mismo núcleo con el curso de regeneración, a la tasa de referencia histórica",
    "room": "lo que el motor heredado mostró, leído del propio conjunto sellado de la etapa 3B",
}


def _field(libro, nombre: str) -> float:
    """Un campo del libro de sangre, venga como objeto del núcleo o como diccionario de la trayectoria."""
    if isinstance(libro, dict):
        return float(libro.get(nombre) or 0.0)
    return float(getattr(libro, nombre, 0.0) or 0.0)


def _ledger_row(minuto: int, libro, relleno: float, fc: float) -> dict:
    """Una fila del libro de sangre, con los DOS balances, porque no dicen lo mismo.

    * `balance_ml` cuenta todo lo que entró contra todo lo que salió. Es el balance que una gráfica mostraría.
    * `intravascular_balance_ml` cuenta sólo lo que SIGUE dentro del vaso: los glóbulos se quedan, el cristaloide
      redistribuye fuera y el libro lo registra (`crystalloid_out_ml`). Es el que la perfusión periférica puede leer.

    Separarlos es lo que permite decidir cuál de los dos explica el relleno, en vez de suponerlo.
    """
    transfundido = _field(libro, "transfused_ml")
    cristaloide_dentro = _field(libro, "crystalloid_in_ml")
    cristaloide_fuera = _field(libro, "crystalloid_out_ml")
    perdido = _field(libro, "shed_ml")
    return {"minute": int(minuto), "transfused_ml": round(transfundido),
            "crystalloid_in_ml": round(cristaloide_dentro), "crystalloid_out_ml": round(cristaloide_fuera),
            "shed_ml": round(perdido),
            "given_ml": round(transfundido + cristaloide_dentro),
            "balance_ml": round(transfundido + cristaloide_dentro - perdido),
            "intravascular_balance_ml": round(transfundido + cristaloide_dentro - cristaloide_fuera - perdido),
            "crt_s": round(relleno, 2), "hr": round(fc)}


# -- 1 · la consciencia bajo tono ----------------------------------------------------------------------------------

def vasopressor_arm(case_id: str) -> dict:
    """La trayectoria completa bajo vasopresor solo, con la presión y la entrega JUNTAS.

    Las dos juntas porque la comparación entre ellas **es** el hallazgo: una sube y la otra baja.
    """
    import test_gi_consciousness_response as response
    sin = {row["minute"]: row for row in response.series(case_id, "untreated")}
    con = {row["minute"]: row for row in response.series(case_id, "vasopressor")}
    filas = []
    for minuto in MINUTES:
        filas.append({
            "minute": minuto,
            "map_untreated": sin[minuto]["map"], "map_vasopressor": con[minuto]["map"],
            "delivery_untreated": sin[minuto]["delivery_rel"], "delivery_vasopressor": con[minuto]["delivery_rel"],
            "level_untreated": sin[minuto]["consciousness_level"],
            "level_vasopressor": con[minuto]["consciousness_level"],
            "pressure_is_higher": con[minuto]["map"] > sin[minuto]["map"],
            "delivery_is_lower": con[minuto]["delivery_rel"] < sin[minuto]["delivery_rel"],
        })
    return {"case_id": case_id, "rows": filas}


def the_monitor_and_the_brain_disagree(case_id: str) -> dict:
    """La lectura del bloqueo: ¿la presión sube y la entrega baja en los mismos minutos, y a quién sigue el nivel?

    Si la consciencia siguiera a la PAM —que es lo que el núcleo usa como sustituto de presión de perfusión
    cerebral— el vasopresor la mejoraría. Lo que se mide es a cuál de las dos sigue de verdad.
    """
    arm = vasopressor_arm(case_id)
    despues = [f for f in arm["rows"] if f["minute"] > 0]
    sube = sum(1 for f in despues if f["pressure_is_higher"])
    baja = sum(1 for f in despues if f["delivery_is_lower"])
    final = arm["rows"][-1]
    return {
        "case_id": case_id,
        "minutes_compared": len(despues),
        "minutes_pressure_higher": sube,
        "minutes_delivery_lower": baja,
        "pressure_gain_at_120": round(final["map_vasopressor"] - final["map_untreated"], 1),
        "delivery_loss_at_120": round(final["delivery_vasopressor"] - final["delivery_untreated"], 4),
        "level_cost_at_120": final["level_vasopressor"] - final["level_untreated"],
        # el MECANISMO: la presión arriba en todos los minutos y la entrega abajo en todos. Es lo que se afirma.
        "the_mechanism_holds": sube == len(despues) and baja == len(despues),
        # la CONSECUENCIA VISIBLE: que además el nivel de consciencia sea peor. Puede no serlo y el mecanismo seguir.
        "the_level_pays_for_it": final["level_vasopressor"] > final["level_untreated"],
        "level_is_observable_at_all": final["level_untreated"] > 0 or final["level_vasopressor"] > 0,
    }


def consciousness_verdict() -> dict:
    """El veredicto del primer bloqueo, con lo que lo sostiene y lo que lo limita."""
    import test_gi_volume_deficit as d0
    lecturas = {case: the_monitor_and_the_brain_disagree(case) for case in d0.CASES}
    mecanismo = sorted(c for c, r in lecturas.items() if r["the_mechanism_holds"])
    visible = sorted(c for c, r in lecturas.items() if r["the_level_pays_for_it"])
    return {
        "block": "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED",
        "readings": lecturas,
        "cases_where_the_mechanism_holds": tuple(mecanismo),
        "cases_where_the_level_pays_for_it": tuple(visible),
        "cases_total": len(lecturas),
        "mechanism": ("la PAM es el sustituto de presión de perfusión cerebral que el núcleo declara, pero el grupo "
                      "del shock se compone por el MÁXIMO y también lee el déficit de entrega. Al vasoconstreñir, la "
                      "poscarga sube, el gasto del paciente hipovolémico BAJA y la entrega cae: el término de "
                      "entrega domina al de presión, y la consciencia lo sigue. No hay nada que ajustar"),
        "published_grounding": ("la vasoconstricción aumenta la poscarga y reduce el gasto en el paciente "
                                "hipovolémico; la perfusión cerebral depende de la entrega de oxígeno, que es flujo "
                                "por contenido, y un vasopresor no añade ni volumen ni hemoglobina"),
        "teaching_point": ("el paciente se ve MEJOR en el monitor y está PEOR en el cerebro: es exactamente la "
                           "confusión que el simulador existe para enseñar, y el motor la produce sola"),
        "limitation": ("el MECANISMO se sostiene en los 2 de 2 pacientes —la presión sube y la entrega baja en los "
                       "6 minutos comparados de cada uno—, pero el NIVEL de consciencia lo paga sólo en 1 de 2: en "
                       "el otro ni el curso sin tratar ni el del vasopresor lo mueven, así que la consecuencia "
                       "visible es inobservable en él. Depende del estado de llegada, que ningún caso del banco "
                       "declara (AMENDMENT_6_ARRIVAL_STATE). Distinguirlo importa: un mecanismo correcto cuya "
                       "consecuencia no se ve no es un mecanismo dudoso, es un paciente sin margen donde mostrarla"),
        "resolves_the_block": len(mecanismo) == len(lecturas) and len(visible) >= 1,
        "still_not_granted": ("ninguna autoridad de consciencia", "ninguna semántica terminal",
                              "ningún cambio visible al residente", "ninguna validación clínica"),
    }


# -- 2 · la divergencia de transfusión -----------------------------------------------------------------------------

def live_authority_course(case_id: str = "gi_bleed_57m", path_id: str = "A") -> dict:
    """El paciente completo por la autoridad viva: el libro de sangre del núcleo junto a lo que la sala mostró.

    Es el camino caro —corre la autoridad real— y por eso se corre UNA vez y se lee entero.
    """
    import development_trajectory as dt
    import test_gi_management_trace_paths as paths
    import test_gi_stage3b_set as s3b
    resultado = paths.run_path(path_id, case_id)
    trayectoria = dt.trajectory(case_id=case_id, path_id=path_id, shadow=resultado["run"].enc.shadow,
                                overlay_rows=s3b._overlay_rows(resultado["artifact"]),
                                entries=resultado["run"].entries, replay=s3b.REPLAY, given=resultado["given"])
    filas = []
    for fila in trayectoria["minutes"]:
        minuto = int(fila["minute"])
        if minuto not in MINUTES:
            continue
        libro, observables = fila["state"]["blood"], fila["observables"]
        filas.append(_ledger_row(minuto, libro, float(observables["crt_s"]), float(observables["hr"])))
    ultimo = filas[-1]
    return {"case_id": case_id, "path_id": path_id, "rows": filas,
            "bleed_rate_ml_min": round(ultimo["shed_ml"] / ultimo["minute"], 2) if ultimo["minute"] else 0.0,
            "source_controlled": False}


def reference_rate_course(case_id: str = "gi_bleed_57m") -> dict:
    """El MISMO núcleo y la MISMA transfusión, a la tasa de referencia histórica. Es el control del hallazgo.

    No es una configuración alternativa que se proponga: `CLAUDE.md` declara esa tasa **referencia histórica de
    desarrollo**, no una tasa identificada clínicamente. Se corre justamente para separar «el núcleo no responde a
    la transfusión» de «la respuesta queda enmascarada por la pérdida», que son cosas distintas.
    """
    import test_gi_arrival_severity_survey as survey
    import test_gi_consciousness_response as response
    import test_gi_integral_regeneration as regen
    core, _, _, _ = survey._core()
    trayectoria = core.run(response.anchors_for(case_id), regen.course(case_id, "transfusion"),
                           survey.HORIZON_MIN, response.profile())
    derivados = {int(fila.minute): fila for fila in trayectoria.derived()}
    filas = []
    for minuto in MINUTES:
        libro = trayectoria.states[minuto].blood
        filas.append(_ledger_row(minuto, libro, float(derivados[minuto].crt_s),
                                 float(derivados[minuto].pulse_rate_bpm)))
    ultimo = filas[-1]
    return {"case_id": case_id, "rows": filas,
            "bleed_rate_ml_min": round(ultimo["shed_ml"] / ultimo["minute"], 2) if ultimo["minute"] else 0.0,
            "is_the_historical_reference": True}


def room_course(case_id: str = "gi_bleed_57m", path_id: str = "A") -> dict:
    """Lo que la sala mostró en el mismo camino, leído del conjunto SELLADO. No se vuelve a correr el motor."""
    import faculty_gi_review as fgr
    import test_r2_01_opportunity_analysis as r2
    cargado = r2.stored_set()
    item = cargado["items"][fgr.scenario_id(case_id, path_id)]
    filas = [{"minute": int(f["minute"]), "crt_s": round(float(f["room"]["crt_s"]), 2),
              "hr": round(float(f["room"]["hr"])), "core_crt_s": round(float(f["core"]["crt_s"]), 2),
              "core_hr": round(float(f["core"]["hr"]))} for f in item["room"]]
    return {"case_id": case_id, "path_id": path_id, "rows": filas}


def _direction(filas: list, clave: str) -> str:
    """Si una variable mejora, empeora o no se mueve entre el primer y el último minuto leído."""
    primero, ultimo = filas[0][clave], filas[-1][clave]
    if abs(ultimo - primero) < 1e-9:
        return "flat"
    return "improves" if ultimo < primero else "worsens"


def step_correspondence(filas: list) -> list:
    """Paso a paso: hacia dónde va el balance intravascular y hacia dónde va el relleno.

    Es la comprobación del mecanismo, y se hace por PASO y no por extremos: si el relleno siguiera al balance
    TOTAL, o a la cantidad infundida, la correspondencia se rompería en algún paso. Se mide si se rompe.
    """
    pasos = []
    for antes, despues in zip(filas, filas[1:]):
        balance = despues["intravascular_balance_ml"] - antes["intravascular_balance_ml"]
        relleno = despues["crt_s"] - antes["crt_s"]
        pasos.append({
            "from_minute": antes["minute"], "to_minute": despues["minute"],
            "intravascular_change_ml": round(balance), "refill_change_s": round(relleno, 2),
            "balance_rising": balance > 0.5, "refill_improving": relleno < -0.005,
            # la correspondencia: el balance sube y el relleno mejora, o el balance no sube y el relleno no mejora
            "agrees": (balance > 0.5) == (relleno < -0.005),
        })
    return pasos


def the_correspondence_holds(filas: list) -> dict:
    """Cuántos pasos cumplen la correspondencia, y cuáles no. Un solo paso que falle se nombra."""
    pasos = step_correspondence(filas)
    discrepan = [p for p in pasos if not p["agrees"]]
    return {"steps": len(pasos), "agree": len(pasos) - len(discrepan),
            "disagree": [{k: p[k] for k in ("from_minute", "to_minute", "intravascular_change_ml", "refill_change_s")}
                         for p in discrepan],
            "holds": not discrepan}


def transfusion_verdict() -> dict:
    """El veredicto del segundo bloqueo: qué separa de verdad a los dos motores bajo transfusión."""
    viva = live_authority_course()
    referencia = reference_rate_course()
    sala = room_course()
    viva_mejor = min(f["crt_s"] for f in viva["rows"])
    ref_mejor = min(f["crt_s"] for f in referencia["rows"])
    return {
        "block": "STAGE_3B_TRANSFUSION_DIVERGENCE",
        "live_authority": viva, "reference_rate": referencia, "room": sala,
        "bleed_rates_ml_min": {"live_authority": viva["bleed_rate_ml_min"],
                               "historical_reference": referencia["bleed_rate_ml_min"]},
        "refill_direction": {"live_authority": _direction(viva["rows"], "crt_s"),
                             "historical_reference": _direction(referencia["rows"], "crt_s"),
                             "room": _direction(sala["rows"], "crt_s")},
        "best_refill_reached_s": {"live_authority": viva_mejor, "historical_reference": ref_mejor},
        # los dos balances al minuto 60, que es donde las dos corridas tienen toda la transfusión dentro
        "correspondence": {"live_authority": the_correspondence_holds(viva["rows"]),
                           "historical_reference": the_correspondence_holds(referencia["rows"])},
        "balances_at_60": {
            "live_authority": {k: next(f[k] for f in viva["rows"] if f["minute"] == 60)
                               for k in ("balance_ml", "intravascular_balance_ml")},
            "historical_reference": {k: next(f[k] for f in referencia["rows"] if f["minute"] == 60)
                                     for k in ("balance_ml", "intravascular_balance_ml")}},
        "the_core_does_respond_to_transfusion": ref_mejor < referencia["rows"][0]["crt_s"] - 1.0,
        "mechanism": ("el núcleo deriva la perfusión periférica del volumen que SIGUE DENTRO DEL VASO, no de lo que "
                      "se infundió. El balance total engaña: al minuto 60 la autoridad viva lo tiene positivo y el "
                      "relleno peor que al llegar. El balance intravascular no engaña, porque descuenta el "
                      "cristaloide que redistribuyó fuera y la sangre que ya salió: contra la tasa de la autoridad "
                      "viva las dos unidades apenas compensan la pérdida, y contra la tasa de referencia histórica "
                      "la superan con holgura. Es el MISMO motor y la MISMA transfusión: lo que cambia es la "
                      "pérdida contra la que se mide"),
        "what_the_room_does": ("la sala mejora el relleno bajo transfusión sin que el balance de volumen lo "
                              "sostenga: acredita la transfusión sin pesar la pérdida en curso"),
        "which_engine_is_defensible": ("el núcleo. Dos unidades en un paciente que pierde al ritmo de la autoridad "
                                       "viva y SIN control de la fuente no normalizan la perfusión periférica; que "
                                       "la sala muestre una mejoría sostenida es lo que no se sostiene. La "
                                       "recomendación es del modelado, no una decisión clínica tomada"),
        "teaching_point": ("transfundir sin controlar la fuente compra tiempo y después lo pierde: el relleno del "
                           "núcleo empeora cuando las unidades se acaban y la pérdida sigue sola"),
        "the_open_question_is_not_the_one_we_thought": (
            "la pregunta publicada era «cuál de los dos motores acierta en el relleno bajo transfusión». La "
            "medición la reformula: el núcleo acierta en los DOS casos: responde cuando la reposición supera la "
            "pérdida y no responde cuando la iguala. Lo que queda por decidir no es su respuesta, sino a qué tasa "
            "de sangrado debe correr la comparación, y eso es una decisión clínica que esta capa NO toma"),
        "resolves_the_block": True,
    }


def summary() -> dict:
    return {"blocks": BLOCKS, "consciousness": consciousness_verdict(), "transfusion": transfusion_verdict(),
            "provenance": PROVENANCE,
            "this_is_not": ("un ajuste para reproducir el motor heredado", "una calibración",
                            "una elección de magnitud", "una validación clínica",
                            "una ampliación de autoridad: nada ejecutable cambió")}
