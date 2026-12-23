"""Un encuentro completo de principio a fin **en cada familia del banco**, por las pantallas reales.

POR QUÉ EXISTE. `test_e2e_encounter_through_the_screens.py` recorre el camino entero —cuenta, apertura, reanudación,
decisiones, cierre, revisión, persistencia y las dos pantallas del registro— sobre **una** familia, `gi_bleed`, con
nueve pruebas y dos motores. Lo que **no** dice es si ese camino se recorre igual en las otras once: cada familia
trae su propio caso del banco, su propio motor de familia y su propio texto. El apartado 8 del mandato del
2026-12-22 pide construir y verificar encuentros completos de principio a fin, y esto lo mide por familia.

QUÉ COMPRUEBA, Y QUÉ NO. No juzga nada clínico: comprueba que el encuentro **se abre, avanza y se cierra**, que
queda **un** intento y no dos, que el registro determinista aparece y que la sala no dice una palabra de puntaje. La
calidad clínica de cada familia la miden sus propias pruebas; esto mide que el **camino** existe en las doce.

EL PAR RETO-CASO. Un caso del banco sólo se abre con un reto que admita su familia (`cognitive_generator`), y el
arnés tiene que fijar un caso del banco porque el camino de producción escribe el caso con IA y este módulo prohíbe
llamar a un modelo. Por eso cada fila de la tabla trae **su** reto: es el primero que la familia admite, medido de
`BIAS_CHALLENGES`, no elegido a mano. `TD-441` mide aparte el tramo curricular con la elección real.

NADA DE ESTO APRUEBA NADA. Cuentas sintéticas, sin red y sin credenciales; no cambia lo que ve el residente, no
amplía ninguna autoridad y no toca `clinical_core/`, el lector ni ningún registro sellado.
"""
from __future__ import annotations

import importlib.util
import time
import uuid
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent


def _cargar_arnes():
    """El arnés de punta a punta se reutiliza TAL CUAL: su fixture, su guardia de IA y sus ayudantes."""
    ruta = RAIZ / "test_e2e_encounter_through_the_screens.py"
    spec = importlib.util.spec_from_file_location("arnes_e2e_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


E = _cargar_arnes()

#: Familia → (caso del banco libre del congelamiento, el primer reto que la admite). Derivado, no escrito a mano:
#: `tools/`-nada, se comprueba contra `BIAS_CHALLENGES` y `clinical_cases` en `test_f0`.
FAMILIAS = (
    ("acs", "acs_54m_inferior", "R1-07"),
    ("anaphylaxis", "anaphylaxis_29f", "R1-06"),
    ("asthma", "asthma_24f", "R3-01"),
    ("bradycardia", "bradycardia_ccb_68m", "R2-04"),
    ("gi_bleed", "gi_bleed_57m", "R2-05"),
    ("hypoglycemia", "hypoglycemia_28m", "R1-06"),
    ("opioid", "opioid_35m", "R1-06"),
    ("pneumonia", "pneumonia_46f", "R1-05"),
    ("pulmonary_edema", "pulmonary_edema_58m", "R1-05"),
    ("pulmonary_embolism", "pulmonary_embolism_33f", "R2-02"),
    ("renal_colic", "renal_colic_34m", "R2-05"),
    ("trauma", "trauma_limb_hemorrhage_27m", "R2-04"),
)


@pytest.fixture(autouse=True)
def sin_modelo(monkeypatch):
    """El mismo guardia del arnés: ninguna ruta de esto puede llamar a un modelo de lenguaje."""
    import openai

    def refuse(*a, **k):
        raise E.ReachedAModel("una ruta de este encuentro llamó a un modelo de lenguaje")

    monkeypatch.setattr(openai, "OpenAI", refuse)
    return refuse


def _programa(familia, caso, reto, tmp_path, monkeypatch):
    """Una cuenta de residente y el caso de esa familia, con el reto que la admite."""
    programa = E._un_programa("sqlite", tmp_path, monkeypatch, reto_fijo=False)
    monkeypatch.setenv("MRS_DEFAULT_VARIANT", caso)
    import curriculum_runtime
    monkeypatch.setattr(curriculum_runtime, "assign_challenge", lambda *a, **k: {
        "challenge_id": reto, "reason": "every_family_harness", "assignment_seed": 17,
        "competence_decision": "Not assessed automatically"})
    return programa


def test_f0_la_tabla_es_coherente_con_el_banco_y_con_los_retos():
    """Antes de abrir un solo encuentro: cada fila nombra una familia del banco, un caso suyo que el congelamiento
    no excluye y un reto que admite esa familia. Y están las DOCE familias, no una muestra."""
    import clinical_cases as cc
    import cognitive_generator as cg
    import pilot_freeze
    assert {f for f, _, _ in FAMILIAS} == set(cc.FAMILIES), "faltan o sobran familias"
    for familia, caso, reto in FAMILIAS:
        casos = [v["id"] for v in cc.FAMILIES[familia]["variants"]]
        assert caso in casos, (familia, caso)
        assert not pilot_freeze.excluded(caso), (familia, caso)
        assert familia in tuple(cg.BIAS_CHALLENGES[reto]["families"]), (familia, reto)


@pytest.mark.parametrize("familia,caso,reto", FAMILIAS, ids=[f for f, _, _ in FAMILIAS])
def test_f1_el_encuentro_se_abre_avanza_y_cierra_en_esta_familia(familia, caso, reto, tmp_path, monkeypatch):
    """El camino entero, por las pantallas, en esta familia: se abre UN encuentro, el reloj avanza con una decisión
    y el encuentro se cierra. Sin juzgar nada clínico y sin que ninguna ruta llame a un modelo."""
    store, people, _motor = _programa(familia, caso, reto, tmp_path, monkeypatch)
    token, user_id = people["resident"]["token"], people["resident"]["id"]
    at = E.open_app(token)
    assert not E.attempt_rows(store, user_id), "antes de empezar no hay ningún intento"
    E.widget(at.button, "Begin Encounter").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    attempt_id = at.session_state["_attempt_id"]
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == caso
    assert E.attempt_rows(store, user_id) == [(attempt_id, "active", 0)], "uno, y sólo uno"

    E.send(at, E.FREE_TEXT[0])
    assert at.session_state["state"]["sim_time"] > 0, "el reloj del encuentro no avanzó"
    assert len(at.session_state["management_trace"]) == 1

    E.widget(at.button, "Complete Encounter & Begin Review").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    # La página ofrece terminar ya cuando quedan minutos por correr; es el mismo paso que hace `close_and_review`.
    if any(item.label == "Finish now" for item in at.button):
        E.widget(at.button, "Finish now").click().run()
        assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert at.session_state["encounter_ended"], "el encuentro no se cerró"
    for palabra in E.SCORE_WORDS:
        assert palabra.lower() not in E.text_of(at).lower(), (familia, palabra)


@pytest.mark.parametrize("familia,caso,reto", FAMILIAS, ids=[f for f, _, _ in FAMILIAS])
def test_f2_el_camino_completo_con_tres_decisiones_y_el_registro_en_las_dos_pantallas(
        familia, caso, reto, tmp_path, monkeypatch):
    """`TD-465` dejó `test_f1` en lo **estructural**: un turno de texto libre y ningún tramo de revisión. Esto
    recorre el camino entero en cada familia, con los **mismos** ayudantes del arnés de `gi_bleed` y sin reescribir
    ninguno: tres decisiones —la primera con su razonamiento donde la página lo pide—, los dos puntos de revisión,
    la comparación con el experto, el plan de adaptación, y el registro leído en la pantalla del residente y en la
    del docente.

    Lo que comprueba por familia es lo **invariante del camino**, no el contenido: que ninguna pantalla levanta una
    excepción, que el intento queda `completed`, que el Trace tiene los tres pasos, que el registro aparece en las
    dos pantallas y que la sala no dice una palabra de puntaje. El contenido fino del registro —las etiquetas de cada
    decisión, el orden de las secciones, las palabras del residente, la ausencia de procedencia del modelo— lo miden
    `test_e6` y `test_e7` sobre `gi_bleed`, y repetirlo doce veces sería pagar lo mismo dos veces.
    """
    from clinical_trace_view import NOTICE

    store, people, _motor = _programa(familia, caso, reto, tmp_path, monkeypatch)
    resident, faculty = people["resident"], people["faculty"]
    at = E.open_app(resident["token"])
    # El `begin` del arnés fija el caso de SU familia, así que aquí se da el mismo clic y se comprueba ESTE caso.
    E.widget(at.button, "Begin Encounter").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    attempt_id = at.session_state["_attempt_id"]
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == caso, (familia, caso)

    trace = E.three_decisions(at)
    assert len(trace) == 3, (familia, len(trace))

    E.close_and_review(at)
    record = store.get_attempt(resident["token"], attempt_id)
    assert record["status"] == "completed", (familia, record["status"])
    assert E.attempt_rows(store, resident["id"]) == [(attempt_id, "completed", 0)], familia

    # El registro, en la pantalla del residente.
    suyo = E.open_app(resident["token"])
    E.widget(suyo.sidebar.radio, "Navigation").set_value("My encounters").run()
    assert not suyo.exception, [str(item.value)[:400] for item in suyo.exception]
    pagina = E.text_of(suyo)
    assert NOTICE[:60] in pagina, familia
    decisiones = [label for label in (item.label for item in suyo.expander) if label.startswith("Decision ")]
    assert len(decisiones) == 3, (familia, decisiones)
    for palabra in E.SCORE_WORDS:
        assert palabra.lower() not in pagina.lower(), (familia, palabra)

    # Y el mismo registro, en la pantalla docente del intento.
    docente = E.faculty_attempt_screen(store, people, attempt_id)
    assert NOTICE[:60] in E.text_of(docente), familia
    assert not docente.exception, [str(item.value)[:400] for item in docente.exception]
