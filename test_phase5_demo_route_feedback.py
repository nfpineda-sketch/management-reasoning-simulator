"""El décimo paso de la ruta de demostración, recorrido por la pantalla real.

QUÉ FIJA. Que la retroalimentación formativa vinculada al currículo **ocurre en la aplicación**, sobre un encuentro
de desarrollo y ante una persona docente, y que todo lo que esa lectura NO es sigue sin serlo: no evalúa, no asigna,
no puntúa, no llega a ningún residente y no abre ninguna de las dos aprobaciones que siguen pendientes.

CÓMO. Con el arnés de punta a punta ya verificado (`test_e2e_encounter_through_the_screens.py`), reutilizado tal
cual. El encuentro lo hace la propia persona docente por las pantallas: el almacén marca `is_sandbox` a todo intento
de una cuenta que no es de residente, así que ese encuentro **es** de desarrollo por construcción, no por una
etiqueta que esta prueba le ponga.

POR QUÉ ESTE MÓDULO NOMBRA `MRS_TEST_POSTGRES_URL`. El arnés parametriza cada prueba sobre los DOS motores de la
tienda, y el ejecutor escalonado decide si levanta un cluster desechable **leyendo el texto de cada archivo** en
busca de ese nombre. Un archivo que lo necesita a través de un arnés importado es, para esa heurística, invisible:
sin esta línea, las variantes de PostgreSQL se omiten «por configuración». El límite queda en `TD-482`.
"""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent


def _cargar_arnes():
    """El arnés de punta a punta se reutiliza TAL CUAL: su fixture, su guardia de IA y sus ayudantes."""
    ruta = RAIZ / "test_e2e_encounter_through_the_screens.py"
    spec = importlib.util.spec_from_file_location("arnes_e2e_para_la_demostracion", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


E = _cargar_arnes()

program = E.program                       # noqa: F811 - el fixture del arnés, con su motor y sus cuentas
no_language_model = E.no_language_model   # noqa: F811 - y su guardia: ninguna prueba de aquí llama a un modelo


def _encuentro_docente(store, people):
    """El encuentro completo hecho por la persona docente, por las pantallas. Devuelve su identificador.

    La persona docente ELIGE su reto en la pantalla —tiene un selector que el residente no tiene—, y por omisión
    cae en el primero del catálogo, que no admite el caso que el arnés fija. Así que aquí se elige, como en una
    demostración de verdad, el reto que sí lo admite. Sin eso la página responde «This patient variant is not
    available for the selected challenge», que es la conducta correcta de la aplicación y no un defecto.
    """
    token = people["faculty"]["token"]
    at = E.open_app(token)
    E.widget(at.selectbox, "Management challenge").set_value(E.CHALLENGE).run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    attempt_id = E.begin(at)
    E.three_decisions(at)
    E.close_and_review(at)
    record = store.get_attempt(token, attempt_id)
    assert record["status"] == "completed", record["status"]
    assert record["is_sandbox"] is True, "un encuentro docente tiene que ser de desarrollo"
    return attempt_id


# -- 1 · apagada por omisión ---------------------------------------------------------------------------------
def test_g1_apagada_por_omision_no_hay_lectura_curricular_en_ninguna_parte(program):
    """Sin el interruptor, la sección no existe: ni vacía, ni con un aviso, ni con un expander cerrado."""
    import demo_route_feedback as feedback
    import demo_route_screen as screen
    store, people, _engine = program
    attempt_id = _encuentro_docente(store, people)
    record = store.get_attempt(people["faculty"]["token"], attempt_id)

    verdict = feedback.evaluate(record, environ={})
    assert verdict["may_run"] is False
    assert feedback.OFF in verdict["refusals"], verdict["refusals"]

    at = E.open_app(people["faculty"]["token"])
    titulos = [str(item.label) for item in at.expander] if hasattr(at, "expander") else []
    assert not [one for one in titulos if "demonstration" in one.lower()], titulos
    assert screen.render({"store": store, "token": people["faculty"]["token"]}, [record], environ={}) is None


# -- 2 · encendida, el paso ocurre en la pantalla ---------------------------------------------------------------
def test_g2_el_decimo_paso_ocurre_en_la_pantalla_sobre_un_encuentro_de_desarrollo(program, monkeypatch):
    """La lectura curricular del registro de ESE encuentro, en la aplicación real, para la persona docente."""
    import demo_route_feedback as feedback
    store, people, _engine = program
    attempt_id = _encuentro_docente(store, people)
    monkeypatch.setenv(feedback.FLAG, "on")

    record = store.get_attempt(people["faculty"]["token"], attempt_id)
    verdict = feedback.evaluate(record)
    assert verdict["may_run"] is True, verdict["refusals"]

    found = feedback.reading(record, level=1)
    assert found["schema"] and found["framework"]["id"], found["framework"]
    assert found["criteria"], "una lectura sin criterios no es una lectura"
    # El registro que se leyó es el del encuentro, y la lectura lo dice por su digesto, no por su nombre.
    assert found["trace"]["trace_digest"], found["trace"]
    estados = {item["status"] for item in found["criteria"]}
    assert estados <= {feedback.cv.EVIDENCE_PRESENT, feedback.cv.NO_EVIDENCE, feedback.cv.UNREADABLE}, estados

    # Y la pantalla la dibuja: el portal docente la ofrece y la sección aparece con su encabezado.
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    texto = E.text_of(at)
    assert "Faculty demonstration" in texto or "demostración" in texto.lower(), texto[:600]


# -- 3 · el encuentro de un residente nunca se lee aquí ----------------------------------------------------------
def test_g3_el_encuentro_de_un_residente_se_rechaza_aunque_el_interruptor_este_encendido(program, monkeypatch):
    """La condición que la decisión docente pone por escrito: ese marco no lee el encuentro de un residente."""
    import demo_route_feedback as feedback
    store, people, _engine = program
    attempt_id = E.completed_encounter(store, people)
    monkeypatch.setenv(feedback.FLAG, "on")
    record = store.get_attempt(people["resident"]["token"], attempt_id)
    assert record["is_sandbox"] is False, "el encuentro de un residente no es de desarrollo"

    verdict = feedback.evaluate(record)
    assert verdict["may_run"] is False
    assert feedback.NOT_A_DEVELOPMENT_ENCOUNTER in verdict["refusals"], verdict["refusals"]
    # Y la pantalla de demostración no lo lista siquiera.
    import demo_route_screen as screen
    assert screen.development_encounters([record]) == []


# -- 4 · lo que esto no abre ------------------------------------------------------------------------------------
def test_g4_ninguna_de_las_dos_aprobaciones_pendientes_queda_abierta(program, monkeypatch):
    """El alcance de uso no es una aprobación, y esta ruta no lo convierte en una."""
    import curricular_registry as registry
    import demo_route_feedback as feedback
    store, people, _engine = program
    monkeypatch.setenv(feedback.FLAG, "on")
    attempt_id = _encuentro_docente(store, people)
    record = store.get_attempt(people["faculty"]["token"], attempt_id)

    verdict = feedback.evaluate(record)
    assert verdict["may_run"] is True, verdict["refusals"]
    assert verdict["approval"] == registry.NOT_APPROVED, verdict["approval"]
    assert verdict["may_be_read_formatively"] is False
    assert verdict["may_assess_competence"] is False
    assert verdict["may_be_used_with_residents"] is False
    assert verdict["use_decision"] == feedback.USE_DECISION, verdict["use_decision"]
    assert verdict["use_scope"] == registry.DEVELOPMENT_FORMATIVE_USE, verdict["use_scope"]


# -- 5 · la puerta del documento sigue cerrada para el marco provisional ------------------------------------------
def test_g5_control_el_marco_provisional_sigue_sin_poder_leer_evidencia():
    """Control: la segunda especialidad no entra por esta puerta, porque su documento no está verificado."""
    import curricular_registry as registry
    with pytest.raises(Exception) as fallo:
        registry.framework_for(registry.internal_hospital_medicine(), level=1)
    assert "provisional" in str(fallo.value).lower(), str(fallo.value)
    assert registry.may_read_evidence(registry.internal_hospital_medicine()) is False


# -- 6 · leer no escribe ------------------------------------------------------------------------------------------
def test_g6_leer_la_lectura_no_cambia_el_intento(program, monkeypatch):
    """Una lectura no es un hecho del encuentro: el intento queda igual, campo por campo."""
    import demo_route_feedback as feedback
    store, people, _engine = program
    monkeypatch.setenv(feedback.FLAG, "on")
    attempt_id = _encuentro_docente(store, people)
    token = people["faculty"]["token"]
    antes = copy.deepcopy(store.get_attempt(token, attempt_id))
    feedback.reading(antes, level=1)
    feedback.reading(store.get_attempt(token, attempt_id), level=1)
    despues = store.get_attempt(token, attempt_id)
    assert despues == antes, "la lectura escribió algo en el intento"


# -- 7 · ni puntaje ni juicio -------------------------------------------------------------------------------------
def test_g7_la_lectura_no_trae_puntaje_ni_veredicto_por_criterio(program, monkeypatch):
    """Lo que la metodología prohíbe: ningún puntaje, ningún «cumple/no cumple», ningún ranking."""
    import demo_route_feedback as feedback
    store, people, _engine = program
    monkeypatch.setenv(feedback.FLAG, "on")
    attempt_id = _encuentro_docente(store, people)
    found = feedback.reading(store.get_attempt(people["faculty"]["token"], attempt_id), level=1)

    for criterion in found["criteria"]:
        assert "score" not in criterion and "points" not in criterion, criterion.keys()
        assert criterion["status"] != "MET" and criterion["status"] != "NOT_MET", criterion["status"]
    for fila in feedback.rows(found):
        assert not any(str(value).strip().replace(".", "", 1).isdigit() for key, value in fila.items()
                       if key != "Minutes with evidence"), fila
    assert "never a judgment" in found["what_this_is_not"], found["what_this_is_not"]
    assert "not an assessment" in feedback.WHAT_IT_IS_NOT.lower()
    assert "NOT approved" in feedback.NOT_APPROVED_NOTE


# -- 8 · el módulo no toca el núcleo ni concede autoridad -----------------------------------------------------------
def test_g8_el_modulo_no_importa_el_nucleo_ni_enciende_ninguna_autoridad():
    """La misma guardia que la ruta: esta capa lee, y no alcanza `clinical_core` ni ninguna bandera de autoridad."""
    import ast
    for nombre in ("demo_route_feedback.py", "demo_route_screen.py"):
        arbol = ast.parse((RAIZ / nombre).read_text(encoding="utf-8"))
        importa = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
        importa |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
        assert "clinical_core" not in importa, (nombre, importa)
        fuente = (RAIZ / nombre).read_text(encoding="utf-8")
        assert "COMMON_CORE_RUNTIME_AUTHORITY" not in fuente, nombre
        assert "GRANT" not in fuente, nombre


# -- 9 · la pantalla del residente sigue limpia, con el interruptor ENCENDIDO ---------------------------------------
def test_g9_con_el_interruptor_encendido_el_residente_sigue_sin_ver_lectura_curricular(program, monkeypatch):
    """La garantía que el cableado del décimo paso podría haber roto, medida donde podría romperse."""
    import curricular_registry as cr
    import demo_route_feedback as feedback
    store, people, _engine = program
    monkeypatch.setenv(feedback.FLAG, "on")
    E.completed_encounter(store, people)

    at = E.open_app(people["resident"]["token"])
    # La pantalla donde el residente LEE su registro, que es donde una lectura curricular podría colarse: la de
    # arranque no muestra ningún registro, así que medir allí no probaría nada.
    E.widget(at.sidebar.radio, "Navigation").set_value("My encounters").run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    pagina = E.text_of(at)
    # Ni la sección, ni el rótulo de la lectura, ni una sola competencia del marco llegan a esa pantalla. Los
    # nombres se leen del registro: si el marco cambiara sus competencias, esto seguiría midiendo lo mismo.
    import demo_route_screen as screen
    assert screen.HEADING not in pagina and feedback.HEADING not in pagina
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    nombres = [str(c.get("name") or c.get("id") or c) if isinstance(c, dict) else str(c)
               for c in programa["competencies"]]
    assert nombres, "sin competencias que buscar, esta prueba no mediría nada"
    assert [one for one in nombres if one and one in pagina] == []
    # Control positivo de la búsqueda: el mismo método SÍ encuentra el registro que esa pantalla muestra.
    assert "1 · Management Trace" in pagina, pagina[:300]
    assert "It is not an AI analysis" in pagina


# -- 8 · la lectura de la ruta de los valores de la cabecera, en la pantalla real -------------------------------

def test_g8_apagada_por_omision_la_lectura_de_la_ruta_tampoco_existe(program, monkeypatch):
    """Comparte el interruptor de la sección: sin él no se dibuja nada, ni siquiera esta tabla."""
    import demo_route_feedback as feedback
    import demo_route_screen as screen
    monkeypatch.delenv(feedback.FLAG, raising=False)
    store, people, _ = program
    attempt_id = _encuentro_docente(store, people)
    record = store.get_attempt(people["faculty"]["token"], attempt_id)
    assert screen.render({"store": store, "token": people["faculty"]["token"]}, [record], environ={}) is None
    at = E.open_app(people["faculty"]["token"])
    texto = E.text_of(at)
    assert "Which engine produces" not in texto and "Qué motor produce" not in texto, texto[:600]


def test_g9_con_el_interruptor_la_tabla_de_la_ruta_esta_en_la_pantalla_docente(program, monkeypatch):
    """La segunda mitad de lo que el encargo pide, en una pantalla real y no en un documento."""
    import demo_route as route
    import demo_route_feedback as feedback
    import demo_route_screen as screen
    monkeypatch.setenv(feedback.FLAG, "on")
    store, people, _ = program
    _encuentro_docente(store, people)
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    texto = E.text_of(at)
    assert "Which engine produces each value on the bedside header" in texto, texto[:800]
    # Y las cuatro filas son las que la tabla declara, con la presión como la única enrutada.
    filas = screen.route_rows()
    assert [fila[screen.ROUTE_COLUMNS["card"]] for fila in filas] == list(route.SCREEN_ROUTE)
    enrutadas = [fila for fila in filas if "physiology_view" in fila[screen.ROUTE_COLUMNS["through"]]]
    assert len(enrutadas) == 1 and enrutadas[0][screen.ROUTE_COLUMNS["card"]] == "NIBP"


def test_g10_la_tabla_de_la_ruta_no_depende_de_que_haya_un_encuentro_que_demostrar(program, monkeypatch):
    """Es una propiedad de la aplicación, no de un intento: con la lista vacía la tabla sigue estando."""
    import demo_route_feedback as feedback
    monkeypatch.setenv(feedback.FLAG, "on")
    store, people, _ = program
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert "Which engine produces each value on the bedside header" in E.text_of(at)


def test_g11_la_tabla_de_la_ruta_se_lee_en_espanol(program, monkeypatch):
    """TD-46: la persona docente la lee en su idioma, y los tres textos de la tabla están traducidos."""
    import demo_route as route
    import demo_route_screen as screen
    import report_language as rl
    for english in (screen.ROUTE_HEADING, screen.ROUTE_CAPTION,
                    *(v for row in route.SCREEN_ROUTE.values()
                      for v in (row["through"], row["what_the_screen_says"]))):
        assert rl.ES.get(english), english[:90]
