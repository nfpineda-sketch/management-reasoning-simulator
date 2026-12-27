"""La ruta de demostración docente, RECORRIDA por las pantallas reales, paso por paso y con su evidencia.

POR QUÉ ESTA PRUEBA ES EL ENTREGABLE Y NO LA TABLA. `demo_route.STEPS` dice dónde ocurre cada paso y qué evidencia
deja; una tabla así puede mentir sin que nadie lo note. Esto la somete: abre un encuentro real con `AppTest`, recorre
los **nueve** pasos que la tabla declara cableados comprobando **la evidencia que cada uno promete**, comprueba que
el décimo **no** está en ninguna pantalla, y mide a qué observables llega la atribución de motor. Un paso que la
tabla declarase cableado y esta prueba no pudiera recorrer haría fallar la serie C.

AISLADA DEL PILOTO. Cuentas sintéticas, sin red y sin credenciales, con la guardia de modelo del propio arnés. No es
el piloto con residentes, que sigue pospuesto.
"""
from __future__ import annotations

import importlib.util
import uuid
from pathlib import Path

import pytest

import demo_route as dr

RAIZ = Path(__file__).resolve().parent


def _cargar_arnes():
    """El arnés de punta a punta se reutiliza TAL CUAL: su fixture, su guardia de IA y sus ayudantes."""
    ruta = RAIZ / "test_e2e_encounter_through_the_screens.py"
    spec = importlib.util.spec_from_file_location("arnes_ruta_demo", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


E = _cargar_arnes()

#: El caso de la demostración y el reto que lo admite, los mismos del arnés: la ruta no elige clínica.
CASO = E.CASE
RETO = E.CHALLENGE


@pytest.fixture(scope="module")
def recorrido(tmp_path_factory):
    """UN encuentro real recorrido entero, y lo que cada paso dejó. Se hace una sola vez: cuesta minutos."""
    import os
    tmp_path = tmp_path_factory.mktemp("ruta")
    monkeypatch = pytest.MonkeyPatch()
    try:
        store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=RETO)
        resident = people["resident"]
        at = E.open_app(resident["token"])
        dejado = {}

        # 1 · el reto quedó en la fila del intento. 2 · la presentación es la del caso del banco.
        attempt_id = E.begin(at)
        dejado["1"] = {"challenge_id": store.get_attempt(resident["token"], attempt_id).get("challenge_id")}
        dejado["2"] = {"variant_id": at.session_state["state"]["encounter_spec"]["variant_id"],
                       "pagina": E.text_of(at)[:4000]}

        # 3 y 5 · la página retiene la orden sola y pide el razonamiento, con su casilla de expectativa.
        E.send(at, "Give 500 mL normal saline IV now.")
        dejado["3"] = {"pending_reasoning": bool(at.session_state["pending_reasoning"]),
                       "casillas": sorted(E.HELD_FIELDS)}
        for label, answer in E.HELD_FIELDS.items():
            E.widget(at.text_area, label).set_value(answer)
        E.widget(at.button, "Complete reasoning & execute held order").click().run()
        dejado["5"] = {"expectativa": E.HELD_FIELDS["What do you expect to happen, or what are you trying to clarify?"]}

        # 4 · el reloj se movió y el Trace tiene su paso.
        dejado["4"] = {"sim_time": at.session_state["state"]["sim_time"],
                       "pasos_del_trace": len(at.session_state["management_trace"])}
        for text in E.FREE_TEXT:
            E.send(at, text)

        # 6, 7 y 8 · los dos puntos de revisión, la comparación y el plan.
        E.close_and_review(at)
        dejado["6"] = {"puntos": [item["review_id"] for item in at.session_state["review_prompts"]]}
        dejado["7"] = {"comparacion_guardada": at.session_state.get("review_completed")}
        dejado["8"] = {"review_completed": at.session_state.get("review_completed")}

        # 9 · el registro, en la pantalla del residente.
        suyo = E.open_app(resident["token"])
        E.widget(suyo.sidebar.radio, "Navigation").set_value("My encounters").run()
        pagina = E.text_of(suyo)
        dejado["9"] = {"pagina": pagina,
                       "decisiones": [l for l in (i.label for i in suyo.expander) if l.startswith("Decision ")]}
        dejado["_attempt_id"] = attempt_id
        dejado["_store"] = store
        dejado["_people"] = people
        yield dejado
    finally:
        monkeypatch.undo()


# -- A · los nueve pasos cableados, con la evidencia que cada uno promete -------------------------------------

def test_a1_el_reto_curricular_queda_en_la_fila_del_intento(recorrido):
    assert recorrido["1"]["challenge_id"] == RETO, recorrido["1"]


def test_a2_la_presentacion_es_la_del_caso_del_banco(recorrido):
    assert recorrido["2"]["variant_id"] == CASO
    assert recorrido["2"]["pagina"].strip(), "la sala tiene que presentar algo"


def test_a3_la_pagina_retiene_la_orden_sola_y_pide_su_razonamiento(recorrido):
    assert recorrido["3"]["pending_reasoning"] is True
    assert recorrido["3"]["casillas"], "sin casillas no hay razonamiento que formular"


def test_a4_la_intervencion_mueve_el_reloj_y_deja_su_paso(recorrido):
    assert recorrido["4"]["sim_time"] > 0
    assert recorrido["4"]["pasos_del_trace"] >= 1


def test_a5_la_expectativa_prospectiva_tiene_su_propia_casilla(recorrido):
    """Es el paso 5 y no el 7: una declaración prospectiva no es una comparación retrospectiva."""
    assert recorrido["5"]["expectativa"]
    assert "What do you expect to happen" in " ".join(recorrido["3"]["casillas"])


def test_a6_7_8_la_reevaluacion_la_comparacion_y_el_plan_se_guardan(recorrido):
    assert len(recorrido["6"]["puntos"]) >= 2, recorrido["6"]
    assert recorrido["7"]["comparacion_guardada"] is True
    assert recorrido["8"]["review_completed"] is True


def test_a9_el_management_trace_esta_en_la_pantalla_del_residente(recorrido):
    from clinical_trace_view import NOTICE
    assert NOTICE[:60] in recorrido["9"]["pagina"]
    assert len(recorrido["9"]["decisiones"]) == 3, recorrido["9"]["decisiones"]
    for palabra in E.SCORE_WORDS:
        assert palabra.lower() not in recorrido["9"]["pagina"].lower(), palabra


# -- B · el décimo paso, que NO está, y la atribución de motor -------------------------------------------------

def test_b1_la_retroalimentacion_curricular_no_llega_a_la_pantalla_del_residente(recorrido):
    """Lo que esta prueba protege no cambió: en la pantalla del RESIDENTE no hay lectura curricular.

    Hasta que el décimo paso se cableó, esto medía además que no la hubiera en ninguna pantalla. Hoy la hay en una
    --la sección de demostración del portal docente, apagada por omisión y sólo sobre encuentros de desarrollo--, y
    por eso la última aserción cambió de `NOT_WIRED` a `WIRED`. La garantía de arriba, que es la que importaba, se
    mide exactamente igual que antes; y que la pantalla del residente siga limpia CON el interruptor encendido lo
    fija `test_phase5_demo_route_feedback.py::test_g9`, que es la comprobación que esta prueba no podía hacer.
    """
    import curricular_registry as cr
    pagina = recorrido["9"]["pagina"]
    # Ninguna competencia del marco de referencia llega a la pantalla del residente. Los nombres se leen del
    # registro, no se escriben aquí: si el marco cambiara sus competencias, esto seguiría midiendo lo mismo.
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    competencias = [str(c.get("name") or c.get("id") or c) if isinstance(c, dict) else str(c)
                    for c in programa["competencies"]]
    assert competencias, "sin competencias que buscar, esta prueba no mediría nada"
    presentes = [nombre for nombre in competencias if nombre and nombre in pagina]
    assert presentes == [], presentes
    # Y el control positivo de la búsqueda: el mismo método SÍ encuentra algo que la página sin duda contiene.
    assert [nombre for nombre in ("Decision", "Management Trace") if nombre in pagina]
    paso = next(r for r in dr.STEPS if r["step"].startswith("10"))
    assert paso["status"] == dr.WIRED
    assert "demo_route_screen" in paso["where"] and "desarrollo" in paso["where"]


def test_b2_solo_la_presion_dice_que_motor_la_produjo_en_la_pantalla():
    """En la PANTALLA la atribución llega a la presión y a nada más. Eso no cambió."""
    found = dr.engine_attribution()
    assert found["with_engine_attribution"] == ["sbp", "dbp", "map"]
    assert len(found["without_engine_attribution"]) == 9
    assert found["coverage"] == "3 de 12"
    assert len(found["engines"]) == 3
    assert found["switch_is_off_by_default"] is True
    assert "inventar procedencia" in found["what_a_demonstration_may_claim"]


def test_b2b_en_la_capa_de_desarrollo_la_cuenta_es_otra_y_se_dice_cual_es():
    """La segunda cuenta: dónde pone cada motor cada variable, leído de la capa de desarrollo."""
    import development_trajectory as dt
    found = dr.engine_attribution()
    assert found["development_variables"] == [v.key for v in dt.VARIABLES]
    assert found["development_coverage"] == "10 de 12"
    assert found["the_legacy_engine_does_not_show_it"] == ["lactate", "hb"]
    assert found["the_core_does_not_declare_it"] == []
    # Las dos cuentas son distintas y el texto obliga a decir de cuál se habla.
    assert found["coverage"] != found["development_coverage"]
    assert "PANTALLA" in found["what_a_demonstration_may_claim"]
    assert "DESARROLLO" in found["what_a_demonstration_may_claim"]


def test_b2c_control_cruzar_las_dos_tablas_por_nombre_cuenta_coincidencias_y_no_motores():
    """Por qué la cuenta de desarrollo NO se obtiene cruzando las dos tablas: el control del error que lo probó.

    El núcleo llama `monitor_rate_bpm` a lo que el motor heredado llama `hr`, así que un cruce por nombre entre los
    observables de cabecera y esta tabla sólo acierta donde los dos ya usaban la misma palabra. Esta prueba fija
    que ese cruce da MENOS de lo que la tabla declara, para que nadie lo reintroduzca creyendo que mide motores.
    """
    import development_trajectory as dt
    import test_mechanism_matrix_analysis as mm
    por_heredado = {v.legacy: v for v in dt.VARIABLES if v.legacy}
    cruce = [name for name in mm.OBSERVABLE if name in por_heredado]
    declarado = [v.key for v in dt.VARIABLES if v.core and v.legacy]
    assert len(cruce) < len(declarado), {"cruce": cruce, "declarado": declarado}
    # Y la asimetría que lo causa, nombrada: el núcleo y el heredado no llaman igual a la frecuencia.
    frecuencia = next(v for v in dt.VARIABLES if v.key == "hr")
    assert frecuencia.core != frecuencia.legacy, frecuencia


# -- C · que la tabla no mienta -------------------------------------------------------------------------------

#: Los pasos que ESTA prueba recorre de verdad, con la prueba que lo hace. Es el amarre: un paso declarado cableado
#: que no esté aquí hace fallar `test_c1`.
RECORRIDOS = {
    "1": "test_a1", "2": "test_a2", "3": "test_a3", "4": "test_a4", "5": "test_a5",
    "6": "test_a6_7_8", "7": "test_a6_7_8", "8": "test_a6_7_8", "9": "test_a9",
    # El décimo lo recorre otro archivo, porque ocurre en otra pantalla: se nombra entero para que se pueda abrir.
    "10": "test_phase5_demo_route_feedback.py::test_g2",
}


def test_c1_todo_paso_declarado_cableado_lo_recorre_esta_prueba():
    declarados = {row["step"].split(" ")[0] for row in dr.STEPS if row["status"] == dr.WIRED}
    assert declarados == set(RECORRIDOS), {"declarados sin recorrer": declarados - set(RECORRIDOS),
                                           "recorridos sin declarar": set(RECORRIDOS) - declarados}
    found = dr.steps()
    assert found["wired_count"] == 10 and found["total"] == 10
    assert found["not_wired"] == []


def test_c2_la_distincion_entre_ruta_y_trayectoria_offline_esta_escrita_y_es_la_del_encargo():
    found = dr.steps()["what_counts_as_integration"]
    assert "AppTest" in found["a_route"]
    assert "NO es integración" in found["offline_only"]
    assert "el décimo" in found["why_it_matters"]


def test_c3_la_ruta_no_toca_el_nucleo_ni_concede_autoridad():
    import ast
    fuente = (RAIZ / "demo_route.py").read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    importa = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
    importa |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
    assert "clinical_core" not in importa, importa
    assert not [n for n in ast.walk(arbol) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr in ("write_text", "write_bytes")]


# -- D · la contribución real de cada componente, medida quitándolo ------------------------------------------

def test_d1_sin_el_razonamiento_la_orden_no_se_ejecuta_y_el_reloj_no_avanza(tmp_path, monkeypatch):
    """La ablación del componente que captura el razonamiento: su contribución es una **barrera**, no un trámite.

    Se da la misma orden sola y NO se completan sus casillas. Si la retención contribuye de verdad, la orden no se
    ejecuta y el reloj no se mueve; si fuera decorativa, el encuentro avanzaría igual.
    """
    store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=RETO)
    at = E.open_app(people["resident"]["token"])
    E.begin(at)
    antes = at.session_state["state"]["sim_time"]
    E.send(at, "Give 500 mL normal saline IV now.")
    assert at.session_state["pending_reasoning"], "la orden sola tiene que quedar retenida"
    # Sin completar las casillas: el reloj no se movió y el Trace no ganó un paso ejecutado.
    assert at.session_state["state"]["sim_time"] == antes, "el reloj avanzó sin el razonamiento"
    esperado = dr.ABLATIONS["reasoning_capture"]["what_should_stop"]
    assert "NO se ejecuta" in esperado


def test_d2_sin_contestar_la_revision_el_plan_de_adaptacion_no_se_guarda(tmp_path, monkeypatch):
    """La ablación del componente de revisión: se cierra el encuentro y no se contesta nada."""
    store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=RETO)
    at = E.open_app(people["resident"]["token"])
    E.begin(at)
    E.send(at, E.FREE_TEXT[0])
    E.widget(at.button, "Complete Encounter & Begin Review").click().run()
    if any(item.label == "Finish now" for item in at.button):
        E.widget(at.button, "Finish now").click().run()
    assert at.session_state["encounter_ended"], "el encuentro sí se cierra"
    # Pero la revisión no está completa y no hay plan guardado: ésa es la contribución del componente.
    assert not at.session_state.get("review_completed"), "la revisión no puede darse por completa sin contestarla"
    assert at.session_state.get("review_prompts"), "los puntos existen; lo que falta es la respuesta"


def test_d3_la_tabla_de_ablaciones_cubre_a_los_componentes_que_si_se_pueden_ablacionar():
    """El amarre: cada componente ablacionado nombra pasos que existen, y los no ablacionados dicen por qué."""
    pasos = {row["step"] for row in dr.STEPS}
    for nombre, fila in dr.ablations()["ablations"].items():
        assert set(fila["component_of_steps"]) <= pasos, (nombre, set(fila["component_of_steps"]) - pasos)
        assert nombre in dr.components()["per_component"], nombre
    # El amarre, más fuerte que la frase literal que esta prueba exigía antes de la serie D4-D6: TODO componente
    # está ablacionado o nombrado con su razón en `what_is_not_ablated`. Así no puede quedarse ninguno sin cuenta.
    texto = dr.ablations()["what_is_not_ablated"]
    for nombre in dr.components()["components"]:
        assert nombre in dr.ablations()["ablations"] or nombre in texto, nombre
    assert "no dice nada de su contribución" in texto


def test_d4_sin_objetivo_curricular_la_aplicacion_rechaza_abrir_el_encuentro(tmp_path, monkeypatch):
    """La ablación del currículo, que este módulo daba por no ablacionable: resulta que SÍ mide algo.

    Se deja que la elección curricular devuelva un reto **sin identificador**. La contribución del componente no es
    un adorno del paso 1: el encuentro no se abre. Y lo que importa de verdad es CÓMO no se abre --falla cerrado--,
    porque la alternativa, abrir un encuentro sin objetivo curricular, sería peor que no abrirlo.
    """
    import curriculum_runtime
    _store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=RETO)
    monkeypatch.setattr(curriculum_runtime, "assign_challenge", lambda *a, **k: {
        "challenge_id": None, "reason": "ablacion_sin_curriculo", "assignment_seed": 17,
        "competence_decision": "Not assessed automatically"})
    at = E.open_app(people["resident"]["token"])
    with pytest.raises(Exception) as fallo:        # noqa: PT011 - lo que se mide es QUE falla cerrado, no su tipo
        E.begin(at)
    assert "cognitive challenges" in str(fallo.value), str(fallo.value)[:200]
    # Y el encuentro no quedó a medio abrir.
    assert not at.session_state.get("state", {}).get("sim_time")
    assert "falla cerrado" in dr.ABLATIONS["curriculum"]["what_should_stop"]


def test_d5_el_registro_no_participa_del_encuentro_y_por_eso_se_puede_quitar(tmp_path, monkeypatch):
    """La otra mitad de la corrección: `trace` se daba por no ablacionable y resulta ser un LECTOR puro.

    Es la contraparte exacta de `test_d4`: quitar el currículo detiene el encuentro y quitar el registro no, de modo
    que los dos no podían estar en la misma frase de «sin ellos no hay encuentro que recorrer».

    Y la medida no es «el encuentro corrió igual», que sería trivial: es que durante el encuentro el registro **no
    se invoca ni una vez**. Eso es lo que lo vuelve ablacionable y, a la vez, lo que el proyecto promete de él --que
    sólo lee lo ya ocurrido y no influye en el curso--. Lo que desaparece al quitarlo es la evidencia de los pasos
    que lo leen, no el encuentro.
    """
    import clinical_trace_view as ctv
    _store, people, _motor = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=RETO)
    llamadas = []
    real = ctv.trace_of                               # si se renombrara, esto falla, que es lo correcto
    monkeypatch.setattr(ctv, "trace_of", lambda record: (llamadas.append(1), real(record))[1])
    at = E.open_app(people["resident"]["token"])
    E.begin(at)
    antes = at.session_state["state"]["sim_time"]
    E.send(at, E.FREE_TEXT[0])
    assert at.session_state["state"]["sim_time"] > antes, "el encuentro TIENE que correr sin el registro"
    assert not llamadas, f"el registro se invocó {len(llamadas)} veces DURANTE el encuentro: no sería un lector puro"
    assert "no influye en el curso" in dr.ABLATIONS["trace"]["what_should_stop"]


def test_d6_lo_que_medir_cambio_esta_escrito_y_no_contradice_la_tabla():
    """El amarre de la corrección: los dos ablacionados nuevos salieron de medir, y la tabla ya no dice lo contrario."""
    found = dr.ablations()
    assert {"curriculum", "trace"} <= set(found["ablations"]), sorted(found["ablations"])
    # Lo que ya no se puede sostener: que los cuatro estuvieran en el mismo saco.
    assert "`room` y `engine`" in found["what_is_not_ablated"]
    assert "curriculum" not in found["what_is_not_ablated"].split("no se ablacionan")[0]
    assert "prerrequisito" in found["what_measuring_changed"]


def test_d7_la_lista_de_observables_copiada_es_la_misma_que_la_de_la_matriz():
    """`TD-493`: `demo_route` declara `OBSERVABLE` en vez de importar el módulo de análisis que lee el núcleo.

    Copiar una lista crea una deriva posible, así que se fija: si la matriz mueve una, esto cae. La prueba sí puede
    importar el módulo de análisis --es código de prueba--; `demo_route`, al que importa una pantalla de la
    aplicación, no.
    """
    import ast
    import pathlib

    import test_mechanism_matrix_analysis as mm
    assert tuple(dr.OBSERVABLE) == tuple(mm.OBSERVABLE)
    arbol = ast.parse(pathlib.Path("demo_route.py").read_text(encoding="utf-8"))
    nombres = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
    nombres |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
    assert not any(name.startswith("test_") for name in nombres), sorted(nombres)
    assert "clinical_core" not in nombres
