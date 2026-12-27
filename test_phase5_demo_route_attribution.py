"""De dónde sale cada valor de la cabecera, MEDIDO sobre un encuentro real.

`test_phase5_demo_route.py::test_b2` mide el ALCANCE de la atribución —a cuántos observables llega— leyendo el
dominio que la vista declara. Esto mide la RUTA: se abre un encuentro, se pinta la cabecera con el pintor y la
vista envueltos, y cada valor se explica por lo que la medición recogió. La serie B es el control que impide que la
medición se vuelva una tautología: con la vista apagada la presión deja de estar enrutada, y si la cabecera pintara
algo que no viene de ninguna de las dos fuentes, saldría `UNEXPLAINED` en vez de atribuido.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

import demo_route as dr
import demo_route_attribution as at

RAIZ = Path(__file__).resolve().parent


def _cargar(nombre: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, RAIZ / nombre)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


E = _cargar("test_e2e_encounter_through_the_screens.py", "arnes_atribucion")


@pytest.fixture(scope="module")
def medicion(tmp_path_factory):
    """UN encuentro real, con la cabecera pintada bajo medición. Cuesta minutos: se hace una vez."""
    import resuscitation_room as room
    tmp_path = tmp_path_factory.mktemp("atribucion")
    monkeypatch = pytest.MonkeyPatch()
    try:
        _store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=E.CHALLENGE)
        app = E.open_app(people["resident"]["token"])
        E.begin(app)
        estado = app.session_state["state"]
        observable = dict(estado.get("observable") or {})
        with at.watch() as registro:
            room.monitor_html(observable, "T+0", state=estado)
        yield {"registro": registro, "observable": observable, "estado": estado}
    finally:
        monkeypatch.undo()


# -- A · cada valor de la cabecera, explicado por la medición -------------------------------------------------

def test_a1_la_cabecera_se_pinto_y_la_lectura_la_midio(medicion):
    found = at.attribution(medicion["registro"], observables=tuple(_observables()))
    assert found["measured"] is True
    assert sorted(found["cards"]) == sorted(at.MONITOR_CARDS), "las cuatro tarjetas que la cabecera pinta hoy"


def test_a2_ningun_valor_queda_sin_explicar(medicion):
    """El corazón de la lectura: o la vista lo atendió, o es el observable heredado, o se dice que no se explica."""
    found = at.attribution(medicion["registro"])
    sin_explicar = {r: f for r, f in found["cards"].items() if f["state"] == at.UNEXPLAINED}
    assert sin_explicar == {}, sin_explicar


def test_a3_solo_la_presion_pasa_por_la_vista_y_se_sabe_por_que_lector(medicion):
    """Y la vista responde por el NOMBRE del lector: no es una envoltura global."""
    found = at.attribution(medicion["registro"])
    assert found["fields_the_view_attended"] == ["dbp", "sbp"]
    assert found["cards"]["NIBP"]["state"] == at.ROUTED
    assert sorted(found["cards"]["NIBP"]["through_the_view"]) == ["dbp", "sbp"]
    assert found["reader"] == at.MONITOR_READER
    assert all(c["reader"] == at.MONITOR_READER for c in medicion["registro"].view_calls)
    # Y el matiz que la medición destapa, fijado para que no se lea de más: la vista ATIENDE la presión, y en un
    # encuentro sin un minuto comprometido por la autoridad devuelve el valor del motor heredado SIN marca de
    # motor, porque la vista no reescribe la procedencia del heredado. Enrutado no es lo mismo que rotulado.
    assert [c["engine"] for c in medicion["registro"].view_calls] == [None, None]
    assert "el heredado, que la vista no reescribe" in found["cards"]["NIBP"]["why"]
    assert all(c["state_given"] for c in medicion["registro"].view_calls), "y el lector le pasó el estado"


def test_a3b_en_la_cabecera_ningun_valor_lleva_hoy_marca_de_motor_en_pantalla(medicion):
    """Lo que la persona VE: la distinción de motor está en la ruta, medible, y no en el texto de la cabecera.

    Es la diferencia entre lo que la demostración puede afirmar y lo que la pantalla comunica. Si algún día la
    marca del adaptador se enciende, esta prueba falla y hay que volver a decir qué se ve.
    """
    html = medicion["registro"].monitor_calls[-1]["html"]
    import physiology_view as pv
    marcas = [m for m in (pv.mark_of(v) for v in (medicion["observable"].get("sbp"),)) if m]
    assert marcas == [], "sin su interruptor, el adaptador no pone marca"
    for engine in pv.ENGINES:
        assert engine not in html, engine


def test_a4_los_otros_tres_son_el_observable_heredado_texto_por_texto(medicion):
    """No «se supone»: el texto pintado es exactamente el del observable que el motor heredado dejó escrito."""
    found = at.attribution(medicion["registro"])
    o = medicion["observable"]
    for rotulo, clave in (("HR", "hr"), ("SpO₂", "spo2"), ("RR", "respiratory_rate")):
        fila = found["cards"][rotulo]
        assert fila["state"] == at.LEGACY_OBSERVABLE, (rotulo, fila)
        assert fila["through_the_view"] == [], rotulo
        assert fila["painted"] == str(o.get(clave, "—")), (rotulo, fila["painted"], o.get(clave))


def test_a5_la_cuenta_de_la_cabecera_es_una_de_cuatro_y_no_la_de_doce(medicion):
    """La cuenta de la cabecera y la del dominio son cosas distintas, y la lectura obliga a decir de cuál se habla."""
    found = at.attribution(medicion["registro"], observables=tuple(_observables()))
    assert found["counts"][at.ROUTED] == 1 and found["counts"][at.LEGACY_OBSERVABLE] == 3
    assert found["counts"][at.UNEXPLAINED] == 0
    # Los ocho observables de cabecera que la cabecera NO pinta, cada uno con su sitio y sin motor atribuido.
    assert len(found["not_on_the_monitor"]) == 8
    assert set(found["not_on_the_monitor"]) == set(_observables()) - {"hr", "spo2", "respiratory_rate",
                                                                      "sbp", "dbp"} - {"hr"}
    assert all(sitio for sitio in found["not_on_the_monitor"].values())


def test_a6_la_lectura_dice_lo_que_no_afirma(medicion):
    found = at.attribution(medicion["registro"])
    assert "sombra" in found["what_this_does_not_say"]


# -- B · controles: que la medición no sea una tautología -----------------------------------------------------

def test_b1_un_valor_que_no_viene_de_ninguna_fuente_sale_sin_explicar():
    """El control del falso verde: se fabrica un registro cuyo HTML no cuadra con el observable."""
    registro = at.Record()
    registro.monitor_calls.append({
        "observable": {"hr": 80, "spo2": 95, "respiratory_rate": 18, "sbp": 110, "dbp": 70},
        "state": None, "language": "en",
        "html": ('<small>HR <span class="monitor-unit">/min</span></small>'
                 '<div class="monitor-value">999</div>')})
    found = at.attribution(registro)
    assert found["cards"]["HR"]["state"] == at.UNEXPLAINED
    assert "999" in found["cards"]["HR"]["why"]
    # Y las tarjetas que faltan del HTML tampoco se dan por buenas.
    assert found["cards"]["NIBP"]["state"] == at.UNEXPLAINED


def test_b2_sin_render_no_hay_atribucion_y_se_dice_asi():
    found = at.attribution(at.Record())
    assert found["measured"] is False and "sin render" in found["why"]


def test_b3_la_envoltura_devuelve_el_mismo_html_que_el_pintor_sin_envolver():
    """Medir no cambia lo que la pantalla pinta: el control de que la envoltura es transparente."""
    import resuscitation_room as room
    o = {"hr": 92, "spo2": 94, "respiratory_rate": 22, "sbp": 104, "dbp": 62, "pulse_present": True}
    limpio = room.monitor_html(dict(o), "T+0")
    with at.watch() as registro:
        medido = room.monitor_html(dict(o), "T+0")
    assert medido == limpio
    assert room.monitor_html.__module__ == "resuscitation_room", "y la envoltura se deshizo al salir"
    assert registro.painted


def test_b4_sin_pulso_la_cabecera_no_pinta_y_eso_no_es_una_atribucion():
    """La supresión por falta de pulso es un estado propio: atribuirle un motor sería inventarlo."""
    import resuscitation_room as room
    o = {"hr": 0, "spo2": 90, "respiratory_rate": 0, "sbp": 0, "dbp": 0, "pulse_present": False}
    with at.watch() as registro:
        room.monitor_html(dict(o), "T+0")
    found = at.attribution(registro)
    assert found["cards"]["SpO₂"]["state"] == at.SUPPRESSED_WITHOUT_A_PULSE
    assert found["cards"]["NIBP"]["state"] == at.SUPPRESSED_WITHOUT_A_PULSE
    assert found["cards"]["HR"]["state"] == at.LEGACY_OBSERVABLE, "la frecuencia sí se pinta"


# -- C · la lectura del alcance y la de la ruta no se confunden ------------------------------------------------

def test_c1_las_dos_lecturas_son_distintas_y_cada_una_dice_de_que_habla():
    alcance = dr.engine_attribution()
    assert alcance["coverage"] == "3 de 12", "el dominio: cuántos observables tienen atribución declarada"
    assert len(at.MONITOR_CARDS) == 4, "la ruta: cuántos valores pinta la cabecera"
    # `map` tiene atribución en el dominio y NO se pinta en la cabecera: por eso una cuenta no sustituye a la otra.
    assert "map" in alcance["with_engine_attribution"]
    assert "map" not in {c for campos in at.MONITOR_CARDS.values() for c in campos}
    assert "map" in at.ELSEWHERE


def test_c2_la_tabla_declarada_coincide_con_lo_MEDIDO_fila_por_fila(medicion):
    """El amarre. `demo_route.SCREEN_ROUTE` es una declaración; aquí se compara contra lo que la medición recogió.

    Sin esto la tabla podría decir cualquier cosa. Con esto, una fila falsa hace fallar la serie C.
    """
    declarado = dr.screen_route()
    medido = at.attribution(medicion["registro"])
    assert sorted(declarado["cards"]) == sorted(medido["cards"]), "las mismas tarjetas"
    for rotulo, fila in declarado["cards"].items():
        medida = medido["cards"][rotulo]
        assert fila["fields"] == medida["fields"], rotulo
        por_la_vista = "physiology_view" in fila["through"]
        assert bool(medida["through_the_view"]) == por_la_vista, (rotulo, fila["through"], medida)
        esperado = at.ROUTED if por_la_vista else at.LEGACY_OBSERVABLE
        assert medida["state"] == esperado, (rotulo, medida["state"])
    assert declarado["through_the_view"] == medido["fields_the_view_attended"]
    assert declarado["measured_by"] == "test_phase5_demo_route_attribution.py", "y nombra a esta prueba"


def test_c3_el_control_del_amarre_una_fila_falsa_lo_rompe(medicion):
    """Control: si la tabla dijera que la frecuencia pasa por la vista, el amarre tendría que fallar."""
    medido = at.attribution(medicion["registro"])
    fila_falsa = {"fields": ["hr"], "through": "physiology_view.pressure_from, por el nombre del lector"}
    por_la_vista = "physiology_view" in fila_falsa["through"]
    assert bool(medido["cards"]["HR"]["through_the_view"]) != por_la_vista, "la medición la desmiente"


def _observables():
    import test_mechanism_matrix_analysis as mm
    return list(mm.OBSERVABLE)
