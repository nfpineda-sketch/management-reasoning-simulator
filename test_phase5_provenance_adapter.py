"""FD-ROUTE2-03: EL ADAPTADOR QUE COMUNICA EL VALOR Y SU PROCEDENCIA, probado, con su compuerta y su reversión.

QUÉ PRUEBA ESTO. El mandato del 2026-12-22 pide «adaptadores capaces de comunicar el valor fisiológico y su
procedencia, evitando presentar como equivalente un valor heredado y uno calculado por el núcleo», y autoriza
«modificar experimentalmente interfaces y pantallas, siempre que las rutas sean reversibles, estén protegidas por
las compuertas correspondientes y preserven el comportamiento vigente cuando estén desactivadas». Las tres
condiciones se comprueban aquí, no se prometen:

* **reversible y apagado por omisión**: `MRS_PHASE5_PROVENANCE_MARK` sólo se enciende con el literal `shown`, un
  Secret del despliegue no lo enciende, y con él apagado `text()` es exactamente `str(value)`;
* **con compuerta**: una presentación que mezcla dos motores sin declararlos **no sale** y nombra el campo; un
  valor que no lleva su motor dentro no recibe ninguna marca, porque sin procedencia no se afirma ninguna;
* **preserva el comportamiento vigente cuando está desactivado**: el texto visible de los dos lectores de la
  pantalla es el del commit base, carácter por carácter, con el adaptador apagado.

Y lo que el adaptador **no** hace: no le da a ningún lector el valor del núcleo común —`COMMON_VIEW_READERS` sigue
vacío— y no amplía ninguna autoridad. Dice de qué motor viene el valor que el lector ya recibe.
"""
from __future__ import annotations

import ast
import copy
import pathlib

import pytest

import physiology_view as pv

ROOT = pathlib.Path(__file__).resolve().parent
READER = "app.py::_vitals_cells"
MONITOR = "resuscitation_room.py::monitor_html"
ON = {pv.MARK_SWITCH: pv.MARK_SHOWN}


def _carried(engine: str, value=96.0, field="sbp", reader=READER):
    return pv.carry(value, engine=engine, field=field, reader=reader)


# == A · el interruptor: apagado por omisión, y sólo el literal lo enciende =====================================
def test_a1_apagado_por_omision_y_solo_el_literal_lo_enciende():
    assert pv.mark_mode({}) == pv.MARK_OFF
    for value in ("", "   ", "on", "true", "True", "1", "yes", "marked", "routed"):
        assert pv.mark_mode({pv.MARK_SWITCH: value}) == pv.MARK_OFF, value
    assert pv.mark_mode({pv.MARK_SWITCH: "shown"}) == pv.MARK_SHOWN
    assert pv.mark_mode({pv.MARK_SWITCH: " Shown "}) == pv.MARK_SHOWN


def test_a2_un_secret_del_despliegue_no_lo_enciende(monkeypatch):
    """La misma comprobación que `runtime_shadow`: Streamlit copia cada clave escalar de `secrets.toml` al entorno."""
    monkeypatch.setattr(pv, "_named_in_secrets", lambda name: name == pv.MARK_SWITCH)
    assert pv.mark_mode({pv.MARK_SWITCH: pv.MARK_SHOWN}) == pv.MARK_OFF
    monkeypatch.setattr(pv, "_named_in_secrets", lambda name: False)
    assert pv.mark_mode({pv.MARK_SWITCH: pv.MARK_SHOWN}) == pv.MARK_SHOWN


def test_a3_es_un_interruptor_distinto_del_de_la_vista():
    """Dos compuertas, no una: enrutar un lector y marcar la procedencia se encienden por separado."""
    assert pv.MARK_SWITCH != pv.SWITCH
    assert pv.mark_mode({pv.SWITCH: pv.MODE_ROUTED}) == pv.MARK_OFF
    assert pv.mode({pv.MARK_SWITCH: pv.MARK_SHOWN}) == pv.MODE_OFF


# == B · apagado, el texto es el de hoy =========================================================================
def test_b1_apagado_el_texto_es_exactamente_str_del_valor():
    for engine in pv.ENGINES:
        value = _carried(engine)
        assert pv.text(value, environ={}) == str(value) == "96.0"
        assert pv.mark_of(value, environ={}) == ""
    assert pv.text(None, environ={}) == "None" and pv.text("—", environ={}) == "—"


def test_b2_encendido_el_valor_heredado_sigue_sin_marca():
    """Lo que no cambió no se dice de otra manera: el motor heredado es el estado de hoy y no lleva marca."""
    assert pv.MARKS[pv.LEGACY_ENGINE]["en"] == "" and pv.MARKS[pv.LEGACY_ENGINE]["es"] == ""
    value = _carried(pv.LEGACY_ENGINE)
    assert pv.text(value, environ=ON) == str(value)
    assert pv.mark_of(value, environ=ON) == ""


@pytest.mark.parametrize("engine", [pv.COMMON_CORE_SHADOW, pv.CERTIFIED_AUTHORITY])
@pytest.mark.parametrize("language", ["en", "es"])
def test_b3_encendido_lo_que_no_escribio_el_heredado_sale_con_su_marca(engine, language):
    value = _carried(engine)
    rendered = pv.text(value, language=language, environ=ON)
    assert rendered.startswith(str(value)) and rendered != str(value)
    assert rendered[len(str(value)):] == pv.MARKS[engine][language] == pv.mark_of(value, language=language,
                                                                                 environ=ON)
    assert pv.MARKS[engine]["en"] != pv.MARKS[engine]["es"]


def test_b4_un_valor_sin_motor_dentro_no_recibe_ninguna_marca():
    """Sin procedencia no se afirma ninguna: ni la heredada, que sería la más fácil de afirmar y es una afirmación."""
    for value in (96.0, 96, None, "—", True, False):
        assert pv.engine_of(value) is None
        assert pv.mark_of(value, environ=ON) == "" and pv.text(value, environ=ON) == str(value)


# == C · la compuerta de la presentación: mezclar sin declarar no sale ==========================================
def test_c1_una_presentacion_de_un_solo_motor_sale_y_dice_cual():
    found = pv.present_pressure({"sbp": _carried(pv.LEGACY_ENGINE), "dbp": _carried(pv.LEGACY_ENGINE, 62.0, "dbp")},
                                reader=READER, environ=ON)
    assert found["engines"] == [pv.LEGACY_ENGINE] and found["mixed"] is False
    assert found["equivalent"] is False and "no son equivalentes" in found["why_not_equivalent"]
    assert found["text"] == {"sbp": "96.0", "dbp": "62.0"}


def test_c2_mezclar_dos_motores_sin_declararlos_no_sale_y_nombra_el_campo():
    values = {"sbp": _carried(pv.LEGACY_ENGINE), "dbp": _carried(pv.COMMON_CORE_SHADOW, 62.0, "dbp")}
    with pytest.raises(pv.PressurePresentationError) as raised:
        pv.present_pressure(values, reader=READER, environ=ON)
    assert pv.COMMON_CORE_SHADOW in str(raised.value) and "no lo declara" in str(raised.value)
    found = pv.present_pressure(values, reader=READER, declares=(pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW),
                                environ=ON)
    assert found["mixed"] is True and sorted(found["engines"]) == sorted([pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW])
    assert found["equivalent"] is False
    # Y los dos valores salen DISTINGUIDOS: el del núcleo lleva su marca y el heredado no.
    assert found["text"]["dbp"].endswith(pv.MARKS[pv.COMMON_CORE_SHADOW]["en"])
    assert found["text"]["sbp"] == "96.0"


NEGATIVE = {
    "un campo que no es del dominio": ({"lactate": _carried(pv.LEGACY_ENGINE, 2.0, "lactate")}, READER,
                                       (pv.LEGACY_ENGINE,)),
    "un lector no enrutado": ({"sbp": _carried(pv.LEGACY_ENGINE)}, "un.py::cualquiera", (pv.LEGACY_ENGINE,)),
    "un valor sin motor dentro": ({"sbp": 96.0}, READER, (pv.LEGACY_ENGINE,)),
    "una presentación vacía": ({}, READER, ()),
    "un motor declarado que no existe": ({"sbp": _carried(pv.LEGACY_ENGINE)}, READER,
                                         (pv.LEGACY_ENGINE, "UN_MOTOR_CUALQUIERA")),
    "un motor declarado del que no trae valor": ({"sbp": _carried(pv.LEGACY_ENGINE)}, READER,
                                                 (pv.LEGACY_ENGINE, pv.CERTIFIED_AUTHORITY)),
    "un motor que trae y no declara": ({"sbp": _carried(pv.CERTIFIED_AUTHORITY)}, READER, (pv.LEGACY_ENGINE,)),
}


@pytest.mark.parametrize("case", sorted(NEGATIVE))
def test_c3_los_controles_negativos_fallan_cerrado(case):
    values, reader, declares = NEGATIVE[case]
    assert pv.presentation_problems(values, reader, declares), case
    with pytest.raises(pv.PressurePresentationError):
        pv.present_pressure(values, reader=reader, declares=declares, environ=ON)


def test_c4_la_compuerta_es_la_misma_clase_de_error_que_la_de_la_comparacion():
    assert issubclass(pv.PressurePresentationError, pv.PressureViewError)
    assert pv.COMMON_VIEW_READERS == frozenset() and pv.UNROUTED_DOMAIN_READERS_REMAIN is True
    assert pv.common_view_problems(READER) == ["no_reader_is_allowed_the_common_view",
                                               "unrouted_domain_readers_remain"]


# == D · la pantalla: con el adaptador apagado, el texto es el del commit base ==================================
def _base_source(name: str) -> str:
    import subprocess
    done = subprocess.run(["git", "show", f"86ba95f:{name}"], cwd=str(ROOT), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def _standalone(source: str, function: str, extra=None):
    tree = ast.parse(source)
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == function]
    assert len(found) == 1, function
    namespace: dict = dict(extra or {})
    exec(compile(ast.Module(body=found, type_ignores=[]), f"<{function}>", "exec"), namespace)
    return namespace[function]


def _anchored(sbp=96.0, minute=20) -> dict:
    anchor = {"record_type": pv.ANCHOR_TYPE, "authority_state": pv.STATE_AUTHORITY_OCCURRED, "grant_id": "G-1",
              "last_authority_minute": minute, "last_pressure": {"sbp": sbp, "dbp": 62.0, "map": 73.0}}
    return {"observable": {"sbp": sbp, "dbp": 62.0, "map": 73.0, "hr": 124, "spo2": 96, "respiratory_rate": 22,
                           "pulse_present": True, "rhythm": "Sinus rhythm", "crt": 4, "extremities": "Cool",
                           "mental_status": "Alert", "respiratory_support": "Room air",
                           "work_of_breathing": "Normal"},
            "sim_time": minute, pv.PROVENANCE_ANCHOR_KEY: anchor}


@pytest.mark.parametrize("routed", [None, pv.MODE_ROUTED])
def test_d1_el_monitor_apagado_el_adaptador_dibuja_el_html_del_base(monkeypatch, routed):
    import resuscitation_room as today
    before = _standalone(_base_source("resuscitation_room.py"), "monitor_html",
                         {"escape": __import__("html").escape,
                          "MONITOR_WORDS_ES": today.MONITOR_WORDS_ES})
    monkeypatch.delenv(pv.MARK_SWITCH, raising=False)
    if routed is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, routed)
    state = _anchored()
    for language in ("en", "es"):
        left = before(copy.deepcopy(state["observable"]), "+20 min", language=language)
        assert today.monitor_html(copy.deepcopy(state["observable"]), "+20 min", language=language) == left
        assert today.monitor_html(copy.deepcopy(state["observable"]), "+20 min", language=language,
                                  state=copy.deepcopy(state)) == left


def test_d2_encendido_el_monitor_distingue_el_valor_que_escribio_la_autoridad(monkeypatch):
    """El problema real que esto resuelve: hoy la sala presenta igual un valor heredado y uno de la autoridad."""
    import resuscitation_room as today
    monkeypatch.setenv(pv.SWITCH, pv.MODE_ROUTED)
    monkeypatch.setenv(pv.MARK_SWITCH, pv.MARK_SHOWN)
    state = _anchored()
    with_anchor = today.monitor_html(copy.deepcopy(state["observable"]), "+20 min", state=copy.deepcopy(state))
    legacy = dict(state, **{pv.PROVENANCE_ANCHOR_KEY: None})
    without = today.monitor_html(copy.deepcopy(state["observable"]), "+20 min", state=legacy)
    assert pv.MARKS[pv.CERTIFIED_AUTHORITY]["en"].strip() in with_anchor
    assert pv.MARKS[pv.CERTIFIED_AUTHORITY]["en"].strip() not in without
    assert "96.0/62.0" in with_anchor and "96.0/62.0" in without
    # Sin el estado no se afirma nada, ni siquiera con las dos compuertas encendidas.
    assert pv.MARKS[pv.CERTIFIED_AUTHORITY]["en"].strip() not in today.monitor_html(
        copy.deepcopy(state["observable"]), "+20 min")


@pytest.mark.parametrize("language", ["en", "es"])
def test_d3_las_celdas_de_constantes_distinguen_lo_mismo_y_apagadas_no(monkeypatch, language):
    today = _standalone((ROOT / "app.py").read_text(encoding="utf-8"), "_vitals_cells")
    state = _anchored()
    snapshot = {"sim_time_min": 20, **state["observable"]}
    monkeypatch.setenv(pv.SWITCH, pv.MODE_ROUTED)
    monkeypatch.delenv(pv.MARK_SWITCH, raising=False)
    apagado = dict(today(dict(snapshot), language, state=copy.deepcopy(state)))
    monkeypatch.setenv(pv.MARK_SWITCH, pv.MARK_SHOWN)
    encendido = dict(today(dict(snapshot), language, state=copy.deepcopy(state)))
    label = "BP · MAP" if language == "en" else [k for k in apagado if "/" in str(apagado[k])][0]
    assert apagado != encendido
    assert [value for value in encendido.values() if pv.MARKS[pv.CERTIFIED_AUTHORITY][language] in str(value)]
    assert all(str(value).replace(pv.MARKS[pv.CERTIFIED_AUTHORITY][language], "") in str(apagado.get(key, value))
               for key, value in encendido.items())
    assert label in apagado or label in encendido


# == E · lo que el adaptador NO hace ============================================================================
def test_e1_no_le_da_a_ningun_lector_el_valor_del_nucleo_comun():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    for reader in pv.ROUTED_READERS:
        assert pv.common_view_problems(reader)
    # El adaptador marca el motor del valor que el lector YA recibe; no elige el valor.
    source = (ROOT / "physiology_view" / "__init__.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    marked = [node for node in tree.body if isinstance(node, ast.FunctionDef)
              and node.name in ("mark_of", "text", "present_pressure", "mark_for_reader", "presentation_problems")]
    assert len(marked) == 5
    for node in marked:
        names = {child.id for child in ast.walk(node) if isinstance(child, ast.Name)}
        assert "COMMON_VIEW_READERS" not in names, node.name


def test_e2_la_vista_sigue_sin_importar_nada_del_repositorio():
    tree = ast.parse((ROOT / "physiology_view" / "__init__.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported <= {"__future__", "os", "types", "typing", "streamlit"}


def test_e3_el_numero_de_modulos_raiz_sigue_en_353():
    """El registro sellado fija ese número; el adaptador vive en el paquete y no añade ninguno."""
    import test_physiology_provenance as provenance
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29]* 369 -> 370: lo movió `runtime_respiratory_view.py`, el módulo raíz que publica la
    # PaCO2 y el pH (`TD-605`). Lo que esta guarda protege —que el censo no crezca sin que alguien lo note y
    # diga por qué— sigue protegido: aquí está el motivo, y el módulo no importa `clinical_core`.
    assert provenance.reader_census()["application_root_modules"] == 370
