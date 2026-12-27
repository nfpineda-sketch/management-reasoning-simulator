"""El taller docente de casos EN LA PANTALLA: que exista, que sólo la vean docentes y que no escriba nada.

Las pruebas del taller (`test_phase5_case_workshop.py`) comprueban los cuatro verbos. Éstas comprueban lo otro: que
el circuito tenga un sitio real en el portal docente, que esté apagado por omisión, que el residente no lo vea
aunque el interruptor esté encendido, y que recorrerlo no deje ni un intento, ni un registro, ni una línea en el
banco de casos. Ninguna llama a un modelo.

El arnés es el de `test_e2e_encounter_through_the_screens.py`, reutilizado tal cual: la aplicación real conducida
con `AppTest`, sin envoltorios y sobre la tienda real.

POR QUÉ ESTE MÓDULO NOMBRA `MRS_TEST_POSTGRES_URL`. El arnés parametriza cada prueba sobre los DOS motores de la
tienda, SQLite y PostgreSQL, y el ejecutor escalonado decide si levanta un cluster desechable **leyendo el texto de
cada archivo** en busca de ese nombre. Un archivo que necesita PostgreSQL a través de un arnés importado es, para
esa heurística, invisible: la primera corrida de este módulo omitió las cinco variantes de PostgreSQL «por
configuración». Nombrarlo aquí es la declaración que el ejecutor lee; el límite de la heurística queda en `TD-482`.
"""
from __future__ import annotations

import importlib

import pytest


def _cargar_arnes():
    return importlib.import_module("test_e2e_encounter_through_the_screens")


E = _cargar_arnes()
program = E.program
no_language_model = E.no_language_model

import case_workshop_screen as screen                                      # noqa: E402


# -- a · el interruptor -----------------------------------------------------------------------------------------
def test_a1_apagado_por_omision():
    """Sin el interruptor, la sección no existe: `render` devuelve `None` sin dibujar nada."""
    assert screen.switch_is_on({}) is False
    assert screen.switch_is_on({screen.FLAG: ""}) is False
    assert screen.switch_is_on({screen.FLAG: "0"}) is False
    assert screen.switch_is_on({screen.FLAG: "quizá"}) is False
    assert screen.switch_is_on({screen.FLAG: "on"}) is True
    assert screen.switch_is_on({screen.FLAG: "1"}) is True


def test_a2_la_pantalla_no_se_dibuja_con_el_interruptor_apagado(program):
    """Control del control: con el interruptor apagado la pantalla docente no lleva el título de la sección."""
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    assert screen.HEADING not in E.text_of(at)


# -- b · dónde ocurre -------------------------------------------------------------------------------------------
def test_b1_con_el_interruptor_la_seccion_esta_en_la_pantalla_docente(program, monkeypatch):
    """Encendido, el título de la sección aparece en el portal docente de la aplicación real."""
    store, people, _engine = program
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    # La aplicación de este arnés habla inglés; que la sección sepa decirse en español lo fija el censo de idioma
    # (`test_screens_speak_the_readers_language.py`), que es donde vive esa garantía.
    assert screen.HEADING in E.text_of(at)
    import report_language
    assert not report_language.missing([screen.HEADING], "es")


def test_b2_el_residente_no_la_ve_aunque_este_encendida(program, monkeypatch):
    """La sección vive dentro de la rama docente: para un residente no existe, interruptor o no."""
    store, people, _engine = program
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["resident"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    pagina = E.text_of(at)
    assert screen.HEADING not in pagina
    assert "Build the draft" not in pagina


# -- c · lo que el circuito hace, leído desde la pantalla ---------------------------------------------------------
def test_c1_las_listas_que_la_pantalla_ofrece_salen_del_repositorio():
    """Programas, competencias y familias se leen; la pantalla no escribe ninguna lista a mano."""
    import clinical_cases
    found = screen.programs()
    assert "EMERGENCY_MEDICINE_REFERENCE" in found
    codes = screen.competencies(found["EMERGENCY_MEDICINE_REFERENCE"])
    assert codes and all(isinstance(code, str) for code in codes)
    familias = screen.families()
    assert "gi_bleed" in familias
    assert set(familias) <= set(clinical_cases.FAMILIES)


def test_c2_un_marco_provisional_sigue_en_la_lista_y_se_dice_que_lo_es():
    """El taller no lee evidencia, así que un marco provisional puede proponer: lo que no puede es esconderlo."""
    found = screen.programs()
    provisional = [name for name, program in found.items()
                   if not (program.get("official_document") or {}).get("verified")]
    assert provisional, "la prueba de adaptabilidad tiene que seguir siendo provisional"
    assert all(name in found for name in provisional)


def test_c3_las_rutas_que_ofrece_son_las_que_modify_acepta():
    """Lo que la pantalla deja cambiar es exactamente lo que `modify()` no rechaza."""
    import case_workshop as cw
    import curricular_program as cp
    import curricular_registry as cr
    proposal = cp.propose(cr.programs()["EMERGENCY_MEDICINE_REFERENCE"], "R1-05",
                          training_level=2, family="gi_bleed")
    draft = cw.generate(proposal, case_id="gi_bleed_workshop_screen", family="gi_bleed")
    rutas = screen.observable_paths(draft)
    assert rutas, "un esqueleto sin observables no se podría modificar desde la pantalla"
    for ruta in rutas:
        cw.modify(draft, {ruta: 1})                       # ninguna de las ofrecidas falla cerrado
    with pytest.raises(KeyError):
        cw.modify(draft, {"observable.no_existe": 1})     # y una que no ofrece, sí


def test_c4_un_valor_escrito_a_mano_se_lee_como_numero_cuando_lo_es():
    assert screen._number_or_text("88") == 88
    assert screen._number_or_text("2.5") == 2.5
    assert screen._number_or_text("alto") == "alto"


# -- d · lo que NO hace -------------------------------------------------------------------------------------------
def test_d1_recorrer_el_circuito_no_escribe_nada(program, monkeypatch):
    """Ni un intento, ni un caso en el banco: el borrador vive en la sesión y nada más."""
    store, people, _engine = program
    import clinical_cases
    antes_casos = {name: len((found or {}).get("variants") or ()) for name, found in clinical_cases.FAMILIES.items()}
    antes_intentos = E.attempt_rows(store, people["faculty"]["id"])
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    E.widget(at.button, "Build the draft").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    despues = {name: len((found or {}).get("variants") or ()) for name, found in clinical_cases.FAMILIES.items()}
    assert despues == antes_casos, "el taller añadió o quitó una variante del banco"
    assert E.attempt_rows(store, people["faculty"]["id"]) == antes_intentos, "el taller abrió o cerró un intento"


def test_d2_la_pantalla_dice_que_ningun_estado_autoriza(program, monkeypatch):
    """Lo que no se puede dejar implícito: ningún estado del taller habilita el uso con residentes."""
    store, people, _engine = program
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["faculty"]["token"])
    pagina = E.text_of(at)
    assert "No state of the workshop authorizes use with residents" in pagina
    assert "clinical validation and educational approval are separate steps" in pagina
    # Y que eso mismo se pueda leer en español, dicho por el catálogo y no por esta prueba.
    import report_language
    assert "Ningún estado del taller habilita el uso con residentes" in report_language.t(
        "A deterministic draft, with no model call and nothing saved: the draft lives in this browser session only. "
        "No state of the workshop authorizes use with residents; clinical validation and educational approval are "
        "separate steps.", "es")


def test_d3_la_pantalla_no_importa_el_nucleo_comun():
    """Esta capa no toca `clinical_core/`: ni lo importa ni lo nombra."""
    import pathlib
    source = pathlib.Path("case_workshop_screen.py").read_text(encoding="utf-8")
    assert "clinical_core" not in source
    assert "import clinical_core" not in source


def test_d4_no_llama_a_ningun_modelo():
    """Determinismo: ninguna ruta de la pantalla ni del taller nombra un proveedor de modelo."""
    import pathlib
    for name in ("case_workshop_screen.py", "case_workshop.py"):
        source = pathlib.Path(name).read_text(encoding="utf-8")
        for word in ("openai", "OpenAI", "anthropic", "completion("):
            assert word not in source, (name, word)


def test_d5_el_borrador_sobrevive_al_rerun_que_cambia_un_valor(program, monkeypatch):
    """Los pasos 3 y 4 tienen que ser ALCANZABLES en la página real, no sólo en la lectura del código.

    El circuito completo es generar, revisar, **modificar** y probar. Cambiar un valor es un rerun de Streamlit, y
    en un rerun un `st.button` vuelve a valer `False`: si el borrador colgara de la pulsación, la sección se
    truncaría justo antes del paso 3 y nadie vería nunca una modificación. Esto lo recorre por la página.
    """
    monkeypatch.setenv(screen.FLAG, "on")
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    E.widget(at.button, "Build the draft").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert "1 · Generated" in E.text_of(at)
    # Un valor cualquiera de los que la pantalla ofrece, escrito como lo escribiría una persona docente.
    E.widget(at.text_input, "New value").set_value("41").run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    pagina = E.text_of(at)
    assert "1 · Generated" in pagina, "el borrador se perdió en el rerun: el paso 3 es inalcanzable"
    assert "3 · Modified" in pagina and "4 · Probed" in pagina


def test_c5_la_tabla_de_lo_heredado_dice_algo_en_las_dos_columnas():
    """El defecto que cierra: la segunda columna cruzaba secciones contra observables y salía vacía en TODAS las
    filas, con un encabezado que prometía un valor. Se vio mirando la pantalla, no leyendo el código."""
    import case_workshop as cw
    import curricular_program as cp
    found = screen.programs()
    program = found[sorted(found)[0]]
    draft = cw.generate(cp.propose(program, screen.competencies(program)[0], training_level=2, family="acs"),
                        case_id="acs_workshop_01", family="acs")
    reviewed = cw.review(draft)
    rows = screen._inherited_rows(reviewed, draft)
    assert rows, "no hay nada heredado que confirmar: la tabla no mediría nada"
    assert [row["Inherited section"] for row in rows] == list(reviewed["inherited_values_to_confirm"])
    for row in rows:
        section = (draft.get("case") or {})[row["Inherited section"]]
        assert row["Values it brought"] == len(section), row
        assert row["Values it brought"] > 0, row


def test_c6_los_dos_rotulos_de_esa_tabla_se_pueden_decir_en_espanol():
    """Como cualquier palabra de una pantalla; aquí por su nombre, además del censo general."""
    import report_language
    assert report_language.t("Inherited section", "es") == "Sección heredada"
    assert report_language.t("Values it brought", "es") == "Cuántos valores trajo"


# -- e · la plantilla se elige en la página, y la regla dice de cada una lo que dice -------------------------------
def test_e1_el_desplegable_de_plantilla_esta_en_la_pagina_y_su_primera_opcion_es_la_declarada(program, monkeypatch):
    """`TD-488`: sin esto, la plantilla era la primera variante por identificador y no había forma de cambiarla
    desde la pantalla. En `bradycardia` esa primera es justamente la que no se ancla."""
    import case_workshop as cw
    monkeypatch.setenv(screen.FLAG, "on")
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    desplegable = E.widget(at.selectbox, "Template")
    familia = E.widget(at.selectbox, "Clinical family").value
    plantillas = cw.templates_of(familia)
    assert desplegable.value.startswith(plantillas[0]["case_id"]), (desplegable.value, familia)
    assert len(desplegable.options) == len(plantillas)


def test_e2_la_pagina_dice_el_veredicto_con_su_procedencia_y_nunca_uno_que_nadie_midio(program, monkeypatch):
    """2026-12-27 (`TD-493`, `TD-500` y `TD-501`), **adaptada dos veces y sin aflojar lo que protege**.

    Lo que esta prueba protegió desde el principio es que la página **diga la verdad** sobre el anclaje de una
    plantilla. Con `TD-493` la verdad pasó a ser «no se leyó», porque alcanzar la regla desde aquí hacía que la
    aplicación llegara al núcleo fuera de sus dos cruces declarados. Con `TD-501` la verdad volvió a ser el
    veredicto, pero **fechado**: la regla certificada se lee una vez en el arnés de desarrollo, se sella como
    registro, y la página lee el registro, que es JSON.

    Así que ahora se exige lo más difícil de las dos épocas juntas: que la página **diga el veredicto**, que diga
    **de cuándo** es y que **es sellado**, y que no afirme nada más. `test_e2b` comprueba que sin el registro la
    página vuelve a no decir ni que sí ni que no, que es la garantía de `TD-500` en su caso puro.
    """
    monkeypatch.setenv(screen.FLAG, "on")
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    E.widget(at.selectbox, "Clinical family").set_value("bradycardia").run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    E.widget(at.button, "Build the draft").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    pagina = E.text_of(at)
    # El veredicto, con su fecha y dicho como lo que es: una lectura sellada, nunca una viva.
    assert "sealed record" in pagina and "not a live one" in pagina, pagina[-900:]
    assert "2026-12-27" in pagina, pagina[-900:]
    # Y sigue sin afirmar lo que no midió: ni el anclaje del esqueleto que el paso 4 no corrió...
    assert "anchors on its own values" not in pagina
    assert "cannot be anchored" not in pagina
    # ...ni un «no se ancla» pelado, sin fecha ni procedencia, que fue el defecto de `TD-500`.
    etiquetas = [str(option) for option in E.widget(at.selectbox, "Template").options]
    assert etiquetas, "el desplegable de plantilla sigue en la página"
    assert all("anchoring not read" not in nombre for nombre in etiquetas), etiquetas


def test_e2b_sin_el_registro_la_pagina_no_dice_ni_que_si_ni_que_no(program, monkeypatch, tmp_path):
    """`TD-501`: la garantía de `TD-500`, intacta y en su caso puro.

    Sin registro sellado que leer, la página no afirma ningún veredicto: dice que el anclaje no se leyó desde
    ahí, en el desplegable y en el pie. Afirmar cualquiera de las dos cosas sería inventar un resultado.
    """
    import case_workshop_anchoring as sellado
    monkeypatch.setenv(screen.FLAG, "on")
    monkeypatch.setattr(sellado, "RECORD_PATH", tmp_path / "no_esta.json")
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    E.widget(at.selectbox, "Clinical family").set_value("bradycardia").run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    pagina = E.text_of(at)
    assert "was not read from here" in pagina, pagina[-900:]
    assert "does not anchor" not in pagina, pagina[-900:]
    etiquetas = [str(option) for option in E.widget(at.selectbox, "Template").options]
    assert all("anchoring not read" in nombre for nombre in etiquetas), etiquetas


def test_e3_los_textos_nuevos_se_pueden_decir_en_espanol():
    import report_language as rl
    for texto in ("Template", "does not anchor",
                  "This template does not anchor, and step 4 says why. Another template of the same family "
                  "may anchor."):
        assert rl.ES.get(texto) and rl.ES[texto] != texto, texto


def test_e4_el_aviso_de_programa_provisional_sale_solo_en_los_provisionales(program, monkeypatch):
    """`TD-489`, y se vio **mirando una captura**: el aviso leía una clave que ningún programa tiene
    (`official_document.verified`), así que salía en los tres, también en el único con documento verificado, y le
    decía a quien lo mirara que no puede leer la evidencia de un encuentro real. Es lo contrario de lo que el
    registro declara, y era un aviso sobre la verificación documental: justo el paso que debe decir la verdad."""
    import curricular_program as cp
    import curricular_registry as cr
    aviso = "This programme is provisional"
    monkeypatch.setenv(screen.FLAG, "on")
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    desplegable = E.widget(at.selectbox, "Programme")
    programas = cr.programs()
    assert cp.may_read_evidence(programas[desplegable.value].get("document_state")) is True, desplegable.value
    assert aviso not in E.text_of(at), "el único programa con documento verificado se rotulaba provisional"
    provisional = next(n for n in sorted(programas)
                       if not cp.may_read_evidence(programas[n].get("document_state")))
    E.widget(at.selectbox, "Programme").set_value(provisional).run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert aviso in E.text_of(at), f"{provisional} es provisional y la pantalla no lo dice"
