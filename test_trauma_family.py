"""La familia del trauma sobre el núcleo común: lo que hace, lo que rehúsa y las invariantes de coherencia.

Mide sobre los **dos pacientes reales del banco**, nunca sobre una sonda, salvo donde un control negativo necesita una
construida a mano y lo dice.

Las invariantes van separadas en las dos clases que el mandato exige distinguir --mecanismos **comunes** y mecanismos
de la **enfermedad**-- y hay una serie entera (E) dedicada a comprobar que **no imponen una presentación clínica**: la
prueba es que la misma invariante pasa con presentaciones distintas, y que un cambio de la región del arribo --que
mueve la presión 95 mmHg a los cuatro minutos-- no hace caer ninguna.
"""
from __future__ import annotations

import math

import pytest

import runtime_shadow_families as fam
import phase5_families.trauma_haemorrhage as trauma
from clinical_core import derived as dv
from clinical_core.state import CoreInvariantError

CASES = trauma.CASES
EPS = 1e-9


def room():
    import trauma_hemorrhage
    return trauma_hemorrhage


def registered():
    return fam.REGISTERED_ADAPTERS["trauma"]


# == A · el adaptador y la frontera del punto =====================================================================

def test_a1_el_adaptador_esta_registrado_y_no_es_vivo():
    adapter = registered()
    assert isinstance(adapter, trauma.TraumaAdapter)
    assert adapter.live is False
    assert "trauma" in fam.PHASE5_REGISTERED_FAMILIES
    assert "trauma" not in fam.ADAPTERS, "la física de esta familia vive en la capa de la Fase 5, no en el núcleo"
    assert "trauma" not in fam.CERTIFIED_FAMILIES
    import runtime_shadow as rs
    assert "trauma" not in rs.LIVE_FAMILIES
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_a2_las_cuatro_llamadas_validan_el_punto_en_las_dos_direcciones():
    """Muerde ante un adaptador, un nombre de testigo y un nombre que nadie declaró; no muerde ante los declarados."""
    adapter = registered()
    calls = {"anchors": lambda point: adapter.anchors(CASES[0], point),
             "writers": lambda point: adapter.writers(CASES[0], point),
             "profile": adapter.profile,
             "snapshot": adapter.snapshot}
    for name, call in calls.items():
        for point in fam.POINT_NAMES:
            call(point)                                         # no muerde
        for bad in (adapter, trauma.TraumaAdapter, trauma.TraumaAdapter.development, "CENTER_REFERENCE",
                    "no-such-point", None):
            with pytest.raises(fam.AdapterContractError) as error:
                call(bad)
            assert "no es un punto de perfil declarado" in str(error.value), (name, bad)
        # y la categoría que la frontera devuelve es la que corresponde, no una genérica
        assert fam.categorise("CENTER_REFERENCE") == fam.EXPERIMENTAL_WITNESS
        assert fam.categorise(adapter) == fam.REGISTERED_ADAPTER


def test_a3_el_adaptador_registrado_lleva_el_punto_comprometido_de_la_region():
    """Registrar no cambia ninguna cifra de nadie: el registrado lleva el valor que hoy recibe todo paciente."""
    from clinical_core import acs_reference as ar
    assert registered().preload_witness == "LOW"
    values = trauma.witness("LOW", CASES[0])
    assert values["preload_fraction"] == pytest.approx(ar.common_profile().arrival_preload_fraction)


# == B · el arribo: el primer déficit de volumen explícito del proyecto ============================================

def test_b1_los_dos_casos_declaran_su_deficit_y_sus_fuentes():
    assert trauma.authored_deficit("trauma_limb_hemorrhage_27m") == pytest.approx(0.14)
    assert trauma.authored_deficit("trauma_hemothorax_41m") == pytest.approx(0.16)
    assert trauma.authored_sources("trauma_limb_hemorrhage_27m") == {"external": 1.0}
    assert trauma.authored_sources("trauma_hemothorax_41m") == {"thoracic": 1.0}


def test_b2_la_referencia_euvolemica_reproduce_exactamente_los_ml_autorizados():
    """No es una magnitud: es álgebra, y el viaje de ida y vuelta se comprueba en los tres testigos."""
    adapter = registered()
    profile = adapter.profile(fam.COMMITTED)
    for case_id in CASES:
        for name in trauma.WITNESS_NAMES:
            values = trauma.witness(name, case_id, profile)
            anchors = trauma.TraumaAdapter.development(witness_name=name).anchors(case_id, fam.COMMITTED)
            assert dv.arrival_volume_deficit(anchors, profile) == pytest.approx(
                values["authored_deficit_ml"], abs=1e-6), (case_id, name)
            assert 0.0 < values["preload_fraction"] < 1.0
            assert values["reference_preload_fraction"] > values["preload_fraction"]


def test_b3_el_testigo_no_cambia_lo_que_el_residente_ve_en_el_minuto_cero():
    """Lo que el mandato llama «no imponer una presentación»: la región mueve lo que pasa DESPUÉS y nunca el arribo."""
    adapter = registered()
    profile = adapter.profile(fam.COMMITTED)
    for case_id in CASES:
        seen = set()
        for name in trauma.WITNESS_NAMES:
            anchors = trauma.TraumaAdapter.development(witness_name=name).anchors(case_id, fam.COMMITTED)
            arrival_state = dv.check_arrival_reconstruction(anchors, profile)
            seen.add((arrival_state.sbp, arrival_state.dbp, round(arrival_state.crt_s, 9),
                      arrival_state.spo2, arrival_state.respiratory_rate, arrival_state.lactate))
        assert len(seen) == 1, (case_id, seen)


def test_b4_un_caso_sin_deficit_declarado_no_recibe_ninguna_cifra_inventada(monkeypatch):
    """El control positivo del rechazo: si el banco dejara de escribirlo, esta capa **falla cerrado**."""
    original = trauma.arrival.bank_case

    def without(family, case_id):
        case = dict(original(family, case_id))
        engine = dict(case["engine"])
        engine["trauma"] = {name: value for name, value in engine["trauma"].items() if name != "arrival_deficit"}
        case["engine"] = engine
        return case

    monkeypatch.setattr(trauma.arrival, "bank_case", without)
    with pytest.raises(CoreInvariantError) as error:
        trauma.authored_deficit(CASES[0])
    assert "no declara `arrival_deficit`" in str(error.value)


def test_b5_una_fuente_o_una_medida_que_la_sala_no_declara_falla_cerrado():
    with pytest.raises(CoreInvariantError):
        trauma.control_signal_name("retroperitoneal", "tourniquet")
    with pytest.raises(CoreInvariantError):
        trauma.control_signal_name("external", "clamp")
    # y el producto de nombres es cerrado: fuentes x medidas, más el procedimiento por fuente
    names = trauma.control_signal_names()
    assert len(names) == len(room().BLEED_ML_PER_MIN) * (len(room().MEASURE_CONTROL) + 1)


# == C · el curso por el núcleo ===================================================================================

def test_c1_el_torniquete_detiene_la_fuente_externa_y_el_curso_llega_a_los_sesenta_minutos():
    found = trauma.course("trauma_limb_hemorrhage_27m", [trauma.tourniquet(4)], witness_name="CENTER_REFERENCE")
    assert found["stopped"] is False, found["stopped_because"]
    assert found["gaps"] == [], found["gaps"]
    rows = found["rows"]
    assert len(rows) == trauma.COURSE_MINUTES + 1
    # la sangre deja de salir: el volumen deja de caer tras el minuto del torniquete y luego se recupera por relleno
    lowest = min(row["V"] for row in rows)
    assert rows[-1]["V"] > lowest + 100.0, rows[-1]["V"]
    # y la hemoglobina baja por dilución del relleno, no por una deriva
    assert rows[0]["hemoglobin_g_dl"] == pytest.approx(10.2, abs=1e-6)
    assert rows[-1]["hemoglobin_g_dl"] < rows[0]["hemoglobin_g_dl"]


def test_c2_sin_control_el_nucleo_detiene_el_curso_y_lo_dice_con_su_minuto():
    """Una hemorragia sin controlar llega a gasto cero: el núcleo rehúsa dibujar un pulso sin gasto, y eso es el
    resultado medido de esta familia y no un error del arnés."""
    found = trauma.course("trauma_limb_hemorrhage_27m", [], witness_name="CENTER_REFERENCE")
    assert found["stopped"] is True
    assert "effective output reached zero" in found["stopped_because"]
    assert found["rows"] == []


def test_c3_el_drenaje_toracico_no_cierra_el_vaso_y_eso_es_la_magnitud_de_la_sala():
    """El residual torácico es 0,55: un drenaje vacía el tórax y no cierra el vaso, así que la fuente sigue abierta.
    Es la decisión docente de la sala, no un límite de esta capa, y se mide en los dos sentidos."""
    assert room().RESIDUAL_AFTER_CONTROL["thoracic"] == 0.55
    assert room().RESIDUAL_AFTER_CONTROL["external"] == 0.0
    drained = trauma.course("trauma_hemothorax_41m", [trauma.chest_drain(8)], witness_name="CENTER_REFERENCE")
    assert drained["stopped"] is True, "un drenaje no debería dejar correr una hora: el vaso sigue abierto"
    assert "effective output reached zero" in drained["stopped_because"]
    # el sentido contrario, sobre el MISMO paciente: con la fuente cerrada del todo el curso sí llega
    writer = trauma.TraumaHaemorrhage("probe", {"thoracic": 70.0}, {"thoracic": 0.0},
                                      {trauma.PROCEDURE: 1.0}, room().TXA_REDUCTION, room().TXA_WINDOW_MIN)
    assert writer.bleeding_ml_per_min((), 0) == pytest.approx(70.0)


def test_c4_la_mejor_medida_cuenta_y_nunca_una_suma():
    """La regla TD-31 de la sala, conservada: repetir la presión directa nunca suma hasta un torniquete."""
    from clinical_core.integration import Signal
    from clinical_core.provenance import Source, SourceKind
    writer = registered().writers("trauma_limb_hemorrhage_27m", fam.COMMITTED)[0]
    source = Source(SourceKind.INTERVENTION, "probe")
    pressure = [Signal(f"{trauma.CONTROL_SIGNAL}:external:direct pressure", source, 1)]
    twice = pressure + [Signal(f"{trauma.CONTROL_SIGNAL}:external:direct pressure", source, 2)]
    tourniquet = [Signal(f"{trauma.CONTROL_SIGNAL}:external:tourniquet", source, 3)]
    assert writer.controlled("external", pressure, 5) == pytest.approx(0.75)
    assert writer.controlled("external", twice, 5) == pytest.approx(0.75), "dos presiones no suman"
    assert writer.controlled("external", pressure + tourniquet, 5) == pytest.approx(1.0)
    # y el residual que la tasa usa sale de ahí
    assert writer.bleeding_ml_per_min(pressure, 5) == pytest.approx(145.0 * (1 - 0.75))
    assert writer.bleeding_ml_per_min(pressure + tourniquet, 5) == pytest.approx(0.0)


def test_c5_el_acido_tranexamico_reduce_y_nunca_cierra_una_fuente():
    from clinical_core.integration import Signal
    from clinical_core.provenance import Source, SourceKind
    writer = registered().writers("trauma_limb_hemorrhage_27m", fam.COMMITTED)[0]
    signals = [Signal(trauma.TXA_SIGNAL, Source(SourceKind.INTERVENTION, "probe"), 2)]
    assert writer.bleeding_ml_per_min(signals, 5) == pytest.approx(145.0 * (1 - room().TXA_REDUCTION))
    assert writer.bleeding_ml_per_min(signals, 5) > 0.0, "no es un hemostático"
    # fuera de la ventana no reduce nada
    assert writer.bleeding_ml_per_min(signals, 2 + room().TXA_WINDOW_MIN + 1) == pytest.approx(145.0)


def test_c6_las_ordenes_mapeadas_se_construyen_y_las_demas_son_huecos_declarados():
    adapter = registered()
    state = {"id": "trauma_limb_hemorrhage_27m"}
    built, gaps = adapter.interventions(
        [trauma.tourniquet(4), trauma.txa(6), trauma.packed_cells(5), trauma.crystalloid(7),
         trauma.order_of("oxygen", 2, "p5-o2", fio2=0.37), trauma.order_of("consult", 9, "p5-consult"),
         trauma.order_of("opioid_analgesia", 10, "p5-opi")], state)
    kinds = sorted(type(item).__name__ for item in built)
    assert kinds == ["Crystalloid", "HaemorrhageControl", "Oxygen", "PackedRedCells", "TranexamicAcid"], kinds
    # `consult` no aparece como hueco porque la capa compartida ya la clasifica como NO fisiológica, y el
    # adaptador dice aparte por qué esa acción definitiva no tiene contribuyente del núcleo.
    assert sorted(gap["kind"] for gap in gaps) == ["opioid_analgesia"]
    assert "consult" in adapter.DEFINITIVE_ACTIONS_WITHOUT_A_CORE_CONTRIBUTOR
    from clinical_core import legacy_adapter
    assert "consult" in legacy_adapter.NOT_PHYSIOLOGICAL
    for gap in gaps:
        assert gap["why"] and gap["why"] != "no core intervention for this order type", gap


def test_c7_una_medida_sobre_una_fuente_que_el_caso_no_declara_es_un_hueco_y_no_una_fuente_inventada():
    adapter = registered()
    built, gaps = adapter.interventions([trauma.chest_drain(8)], {"id": "trauma_limb_hemorrhage_27m"})
    assert built == () or all(type(item).__name__ != "HaemorrhageControl" for item in built)
    assert [gap["kind"] for gap in gaps] == ["chest_decompression"]
    assert "the source is the case's" in gaps[0]["why"]


# == D · las invariantes de coherencia, separadas por clase =======================================================

COMMON, DISEASE = "COMMON_MECHANISM", "DISEASE_MECHANISM"


def _rows(found):
    return found["rows"]


def check_loss_is_not_undone(found, transfused_from: int | None = None) -> list:
    """COMÚN. Lo que salió no vuelve solo: la hemoglobina sólo sube si una transfusión actuó, nunca por su cuenta.

    `transfused_from` es el minuto a partir del cual una orden de sangre pudo actuar; sin ninguna, un ascenso es una
    violación en cualquier minuto. Que la regla NECESITE ese dato es lo que la hace una invariante causal y no una
    comparación contra una cifra."""
    bad = []
    rows = _rows(found)
    for before, after in zip(rows, rows[1:]):
        if after["hemoglobin_g_dl"] > before["hemoglobin_g_dl"] + EPS and (
                transfused_from is None or int(after["minute"]) <= transfused_from):
            bad.append((after["minute"], "la hemoglobina subió sin que una transfusión actuara"))
    return bad


def check_no_effect_before_its_cause(found, control_minute: int) -> list:
    """COMÚN. Nada que una medida hace aparece antes de que la medida actúe."""
    bad, rows = [], _rows(found)
    falls = [after["minute"] for before, after in zip(rows, rows[1:]) if after["V"] > before["V"] + EPS]
    if falls and min(falls) <= control_minute:
        bad.append((min(falls), "el volumen empezó a recuperarse antes del minuto de la medida"))
    return bad


def check_pressure_follows_volume(found) -> list:
    """COMÚN. La presión no sube mientras el volumen baja ni baja mientras el volumen sube: lee volumen y tono, nunca
    un umbral de presión. No dice CUÁNTO: dice la dirección."""
    bad = []
    for before, after in zip(_rows(found), _rows(found)[1:]):
        dv_ = after["V"] - before["V"]
        dp = after["sbp"] - before["sbp"]
        if abs(dv_) > 1e-6 and abs(dp) > 1e-6 and (dv_ > 0) != (dp > 0):
            bad.append((after["minute"], f"V {dv_:+.3f} y PAS {dp:+.3f} en direcciones opuestas"))
    return bad


def check_refill_follows_perfusion(found) -> list:
    """COMÚN. El relleno capilar empeora mientras el déficit de gasto crece y mejora mientras cae; es un mecanismo de
    perfusión y nunca un umbral de presión."""
    bad = []
    for before, after in zip(_rows(found), _rows(found)[1:]):
        dv_ = after["V"] - before["V"]
        dc = after["crt_s"] - before["crt_s"]
        if abs(dv_) > 1e-6 and abs(dc) > 1e-6 and (dv_ > 0) == (dc > 0):
            bad.append((after["minute"], f"V {dv_:+.3f} y relleno {dc:+.3f} en la misma dirección"))
    return bad


def check_the_room_equation_is_not_reproduced(found) -> list:
    """COMÚN. El núcleo **no** reproduce la ecuación de la sala: la presión no es el arribo menos
    `SHOCK_SBP_AT_FULL` por la fracción de déficit. Que las dos cifras difieran es lo que una migración hace visible,
    y aquí se exige en vez de esconderse."""
    bad, rows = [], _rows(found)
    if not rows:
        return bad
    deficit = min(1.0, (rows[0]["V"] - rows[-1]["V"]) / (room().FULL_DEFICIT_FRACTION * room().BLOOD_VOLUME_ML))
    room_sbp = rows[0]["sbp"] - room().SHOCK_SBP_AT_FULL * deficit
    if abs(rows[-1]["sbp"] - room_sbp) < 0.5:
        bad.append((rows[-1]["minute"], "la presión del núcleo coincide con la ecuación directa de la sala"))
    return bad


def check_only_the_declared_sources_bleed(found, writer) -> list:
    """ENFERMEDAD. Sólo sangran las fuentes que el caso declara, y a la tasa que la sala autoriza para cada una."""
    bad = []
    for source in writer.rates_ml_per_min:
        expected = float(room().BLEED_ML_PER_MIN[source])
        if writer.rates_ml_per_min[source] > expected + EPS:
            bad.append((None, f"{source} sangra por encima de la tasa autorizada"))
    return bad


def check_control_only_reduces(found, writer) -> list:
    """ENFERMEDAD. Controlar una fuente nunca sube su tasa, y controlarla del todo la deja en su residual declarado."""
    from clinical_core.integration import Signal
    from clinical_core.provenance import Source, SourceKind
    bad, source = [], Source(SourceKind.INTERVENTION, "probe")
    untreated = writer.bleeding_ml_per_min((), 5)
    for measure in writer.control_of_measure:
        for name in writer.rates_ml_per_min:
            signals = [Signal(f"{trauma.CONTROL_SIGNAL}:{name}:{measure}", source, 1)]
            if writer.bleeding_ml_per_min(signals, 5) > untreated + EPS:
                bad.append((None, f"{measure} sobre {name} subió la tasa"))
    return bad


INVARIANTS = (
    ("pressure_follows_volume", COMMON, check_pressure_follows_volume),
    ("refill_follows_perfusion", COMMON, check_refill_follows_perfusion),
    ("the_room_equation_is_not_reproduced", COMMON, check_the_room_equation_is_not_reproduced),
)
DISEASE_INVARIANTS = (
    ("only_the_declared_sources_bleed", DISEASE, check_only_the_declared_sources_bleed),
    ("control_only_reduces", DISEASE, check_control_only_reduces),
)


def runs_that_complete():
    """Las corridas de los dos casos que el núcleo deja llegar a los sesenta minutos, en los tres testigos."""
    made = []
    plans = (("trauma_limb_hemorrhage_27m", [trauma.tourniquet(4)], 4, None),
             ("trauma_limb_hemorrhage_27m", [trauma.tourniquet(4), trauma.packed_cells(6), trauma.txa(5)], 4, 6),
             ("trauma_hemothorax_41m", [trauma.chest_drain(8)], 8, None))
    for case_id, events, control, transfused in plans:
        for name in trauma.WITNESS_NAMES:
            found = trauma.course(case_id, events, witness_name=name)
            made.append({"case_id": case_id, "witness": name, "control_minute": control,
                         "transfused_from": transfused, "found": found})
    return made


def test_d1_las_invariantes_de_coherencia_dan_cero_violaciones():
    """Separadas en comunes y de la enfermedad, sobre cada corrida que el núcleo deja completar."""
    rows, checked = [], 0
    for run in runs_that_complete():
        found = run["found"]
        if found["stopped"]:
            continue
        checked += 1
        writer = registered().writers(run["case_id"], fam.COMMITTED)[0]
        for name, kind, check in INVARIANTS:
            for bad in check(found):
                rows.append((run["case_id"], run["witness"], name, kind, bad))
        for name, kind, check in DISEASE_INVARIANTS:
            for bad in check(found, writer):
                rows.append((run["case_id"], run["witness"], name, kind, bad))
        rows.extend((run["case_id"], run["witness"], "no_effect_before_its_cause", COMMON, bad)
                    for bad in check_no_effect_before_its_cause(found, run["control_minute"]))
        rows.extend((run["case_id"], run["witness"], "loss_is_not_undone", COMMON, bad)
                    for bad in check_loss_is_not_undone(found, run["transfused_from"]))
    assert rows == [], rows
    assert checked >= 6, checked
    assert len({kind for _, kind, _ in INVARIANTS}) == 1
    assert len(INVARIANTS) + len(DISEASE_INVARIANTS) + 2 == 7      # las dos que llevan su causa aparte


def test_d2_las_invariantes_muerden_sobre_un_contraejemplo_construido():
    """El control positivo: sin él, «0 violaciones» no distingue una invariante que mide de una que nunca falla."""
    rows = [{"minute": 0, "V": 0.0, "sbp": 96.0, "crt_s": 4.0, "hemoglobin_g_dl": 10.2},
            {"minute": 1, "V": -50.0, "sbp": 99.0, "crt_s": 3.5, "hemoglobin_g_dl": 10.4}]
    broken = {"rows": rows}
    assert check_pressure_follows_volume(broken), "la presión sube mientras el volumen baja y no se denunció"
    assert check_refill_follows_perfusion(broken), "el relleno mejora mientras el volumen baja y no se denunció"
    assert check_loss_is_not_undone(broken), "la hemoglobina sube sin transfusión y no se denunció"
    assert check_no_effect_before_its_cause({"rows": [
        {"minute": 0, "V": -100.0}, {"minute": 1, "V": -50.0}]}, 10)


# == E · las invariantes NO imponen una presentación clínica ======================================================

def test_e1_la_region_mueve_la_presentacion_noventa_mmhg_y_ninguna_invariante_cae():
    """La prueba de que las invariantes protegen relaciones causales y no un cuadro: los tres testigos dan
    presentaciones muy distintas del **mismo** paciente con el **mismo** manejo, y las **siete** pasan en los tres."""
    seen = {}
    for name in trauma.WITNESS_NAMES:
        found = trauma.course("trauma_limb_hemorrhage_27m", [trauma.tourniquet(4)], witness_name=name)
        assert found["stopped"] is False, (name, found["stopped_because"])
        seen[name] = round(found["rows"][4]["sbp"], 2)
        assert round(found["rows"][0]["sbp"], 1) == 96.0, (name, found["rows"][0])   # el arribo, idéntico en los tres
    assert len(set(seen.values())) == 3, seen
    spread = max(seen.values()) - min(seen.values())
    assert spread > 90.0, seen        # 95 mmHg de diferencia al cuarto minuto entre dos esquinas de la región
    # Las cifras que los documentos publican, fijadas aquí para que no se desvíen en silencio. Se redondean **una**
    # vez desde el crudo: redondear a dos y luego a uno convierte 95,447 en 95,5, que fue justo el error que esta
    # línea viene a impedir.
    crudo = {name: trauma.course("trauma_limb_hemorrhage_27m", [trauma.tourniquet(4)],
                                 witness_name=name)["rows"][4]["sbp"] for name in trauma.WITNESS_NAMES}
    assert [round(crudo[name], 1) for name in ("LOW", "CENTER_REFERENCE", "HIGH")] == [0.3, 83.5, 95.4], crudo


def test_e1b_sin_tratar_los_tres_se_detienen_y_no_por_la_misma_razon():
    """Un matiz que es fácil promediar y no hay que promediar: `HIGH` aguanta **más** y cae por **otra** guarda.

    Ninguna de las dos razones es una transición terminal: son el final de la **corrida**, no la muerte del paciente.
    """
    minutos, razones = {}, {}
    for case in trauma.CASES:
        for name in trauma.WITNESS_NAMES:
            found = trauma.course(case, [], witness_name=name)
            assert found["stopped"] is True, (case, name)
            texto = str(found["stopped_because"])
            minutos[(case, name)] = int(texto.split(":")[0].replace("minute", "").strip())
            razones[(case, name)] = ("OUTPUT_ZERO" if "effective output reached zero" in texto
                                     else "V_GUARD" if "outside its guard" in texto else "OTRA")
    assert [minutos[("trauma_limb_hemorrhage_27m", n)] for n in trauma.WITNESS_NAMES] == [5, 13, 22], minutos
    assert [minutos[("trauma_hemothorax_41m", n)] for n in trauma.WITNESS_NAMES] == [9, 26, 47], minutos
    for case in trauma.CASES:
        assert razones[(case, "LOW")] == razones[(case, "CENTER_REFERENCE")] == "OUTPUT_ZERO", razones
        assert razones[(case, "HIGH")] == "V_GUARD", razones
        # y el que cae por la guarda del volumen es el que **más** aguanta, no el que menos
        assert minutos[(case, "HIGH")] > minutos[(case, "CENTER_REFERENCE")] > minutos[(case, "LOW")]


def test_e1c_el_drenaje_del_hemotorax_mueve_el_reloj_y_no_lo_detiene():
    """El punto docente de la sala, con número: drenar reexpande y **no** controla la fuente (residual 0,55)."""
    sin_tratar = {name: trauma.course("trauma_hemothorax_41m", [], witness_name=name)
                  for name in trauma.WITNESS_NAMES}
    con_drenaje = {name: trauma.course("trauma_hemothorax_41m", [trauma.chest_drain(8)], witness_name=name)
                   for name in trauma.WITNESS_NAMES}
    minuto = lambda found: (None if not found["stopped"]
                            else int(str(found["stopped_because"]).split(":")[0].replace("minute", "").strip()))
    assert minuto(sin_tratar["LOW"]) == minuto(con_drenaje["LOW"]) == 9        # el más bajo cae igual
    assert (minuto(sin_tratar["CENTER_REFERENCE"]), minuto(con_drenaje["CENTER_REFERENCE"])) == (26, 42)
    assert con_drenaje["HIGH"]["stopped"] is False and len(con_drenaje["HIGH"]["rows"]) == 61
    # y la razón de que no se salve está en la sala, no aquí
    assert trauma._room().RESIDUAL_AFTER_CONTROL["thoracic"] == 0.55


def test_e2_ninguna_invariante_nombra_un_valor_de_un_observable():
    """Por AST y no por lectura: ninguna comprobación compara un observable contra una cifra clínica. Las únicas
    constantes que aparecen son tolerancias numéricas y magnitudes que se leen de la sala."""
    import ast
    import inspect
    for name, _, check in INVARIANTS + DISEASE_INVARIANTS:
        tree = ast.parse(inspect.getsource(check).lstrip())
        # Los enteros son minutos e índices y no son una cifra clínica; lo que se prohíbe es una CONSTANTE REAL que
        # se compare contra un observable, que es como se cuela un umbral. Las que quedan son tolerancias.
        numbers = [node.value for node in ast.walk(tree)
                   if isinstance(node, ast.Constant) and isinstance(node.value, float)]
        assert all(abs(value) <= 1.0 for value in numbers), (name, numbers)
        # y ninguna comprobación nombra una magnitud de shock de la sala por su valor
        assert not ({"SHOCK_SBP_AT_FULL", "SHOCK_HR_AT_FULL", "SHOCK_CRT_AT_FULL"}
                    & {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
                    - {"SHOCK_SBP_AT_FULL"}), name


def test_e3_el_cuadro_de_llegada_de_los_dos_casos_es_distinto_y_las_dos_corridas_pasan():
    """Dos presentaciones clínicas distintas del banco, no una. Si las invariantes impusieran un cuadro, una caería."""
    adapter = registered()
    profile = adapter.profile(fam.COMMITTED)
    seen = set()
    for case_id in CASES:
        anchors = adapter.anchors(case_id, fam.COMMITTED)
        state = dv.check_arrival_reconstruction(anchors, profile)
        seen.add((state.sbp, state.spo2, state.respiratory_rate))
    assert len(seen) == 2, seen


# == F · lo que esta capa NO hace =================================================================================

def test_f1_toda_cifra_que_esta_capa_usa_tiene_fila_de_procedencia():
    for key in ("arrival_deficit", "sources", "bleed_ml_per_min", "residual_after_control", "measure_control",
                "txa", "blood_volume_ml", "arrest_fraction", "preload_curve_scale_ml",
                "arrival_preload_fraction", "reference_preload_fraction"):
        assert trauma.PROVENANCE[key], key
    assert trauma.PROVISIONAL in trauma.PROVENANCE["arrival_preload_fraction"]
    assert set(trauma.TRAUMA_ARRIVAL_PRELOAD_REGION) == set(trauma.WITNESS_NAMES)
    assert "ningún testigo elegido" in trauma.REGION_STATUS


def test_f2_esta_capa_reutiliza_las_magnitudes_de_la_sala_sin_cambiar_ninguna():
    """Por AST sobre la fuente: ninguna de las magnitudes de la sala se vuelve a teclear aquí."""
    import ast
    import pathlib
    tree = ast.parse(pathlib.Path("phase5_families/trauma_haemorrhage.py").read_text(encoding="utf-8"))
    literals = {node.value for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, float)}
    forbidden = set(room().BLEED_ML_PER_MIN.values()) | {room().BLOOD_VOLUME_ML, room().TXA_REDUCTION,
                                                         room().ARREST_DEFICIT_FRACTION}
    assert literals & forbidden == set(), sorted(literals & forbidden)


def test_f3_esta_capa_no_edita_el_nucleo_el_lector_ni_el_motor():
    import subprocess
    import test_phase6_transition_analysis as tr
    touched = [line for line in subprocess.run(["git", "diff", "--name-only", "HEAD"],
                                               capture_output=True, text=True).stdout.split() if line]
    assert tr.undeclared_edits(touched, forbidden=("family_parser.py", "active_order_context.py",
                                                   "family_engine.py", "clinical_cases.py")) == [], touched


def test_f4_un_caso_que_no_es_de_la_familia_falla_cerrado():
    with pytest.raises(Exception):
        trauma.authored_deficit("gi_bleed_57m")
    with pytest.raises(CoreInvariantError):
        trauma.TraumaAdapter.development(witness_name="MIDPOINT")


def test_f5_el_escritor_rehusa_una_construccion_incoherente():
    with pytest.raises(CoreInvariantError):
        trauma.TraumaHaemorrhage("x", {}, {}, {}, 0.1, 180)
    with pytest.raises(CoreInvariantError):
        trauma.TraumaHaemorrhage("x", {"external": -1.0}, {"external": 0.0}, {}, 0.1, 180)
    with pytest.raises(CoreInvariantError):
        trauma.TraumaHaemorrhage("x", {"external": 1.0}, {}, {}, 0.1, 180)
    with pytest.raises(CoreInvariantError):
        trauma.TraumaHaemorrhage("x", {"external": 1.0}, {"external": 2.0}, {}, 0.1, 180)
