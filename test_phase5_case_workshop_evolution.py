"""El quinto verbo del taller: **la evolución de la enfermedad y las alternativas de manejo** (punto 11 del mandato).

QUÉ MIDE, Y CONTRA QUÉ. Cada pieza con su control, porque la comparación de dos manejos es fácil de falsificar:

* **los puntos de extensión** no eligen magnitudes, y se comprueba comparando los escritores de la enfermedad campo a
  campo con los del propio núcleo y los parámetros de los escritores de manejo con la tabla declarada del núcleo;
* **la enfermedad mueve al paciente**, con el control de que sin mecanismo nada se mueve --que es lo que el verbo
  anterior ya decía de sí mismo--;
* **un paso de manejo incompleto no se rellena**: no se construye, dice qué le falta y **no** cambia el curso, que es
  distinto de empeorarlo;
* **las alternativas se separan**, con dos controles: la misma alternativa dos veces da el mismo curso entero (si no,
  «coinciden» no mediría nada), y una diferencia que sólo se ve durante el curso se declara como tal.

QUÉ NO HACE NINGUNA PRUEBA DE AQUÍ. No escribe narrativa, no llama a ningún modelo, no registra nada en el banco
oficial, no aprueba ninguna magnitud, no concede ninguna etapa y no autoriza ningún caso con residentes.

POR QUÉ `opioid` Y NO `gi_bleed`. Porque el oxígeno es la clase de manejo que esa familia ejercita por los escritores
**comunes**, y porque la hemorragia digestiva es el caso con autoridad viva de desarrollo: medir aquí sobre ella
mezclaría esta capa con esa. La familia hemorrágica se corre igual, y hay una prueba que lo comprueba.
"""
from __future__ import annotations

from dataclasses import fields

import pytest

import case_workshop as cw

FAMILIA = "opioid"
PLANTILLA = "opioid_35m"
CASO = "taller_evolucion_demo"
#: Las alternativas de este arnés las declara **el arnés**, no una persona docente: son material de prueba y
#: ninguna está revisada ni aprobada. Lo que se mide es el mecanismo de comparación, no el manejo.
TEMPRANO = {"name": "oxígeno temprano", "steps": [{"kind": "oxygen", "at_minute": 5, "fio2": 0.6}]}
TARDIO = {"name": "oxígeno tardío", "steps": [{"kind": "oxygen", "at_minute": 40, "fio2": 0.6}]}
VOLUMEN = {"name": "volumen sin oxígeno",
           "steps": [{"kind": "crystalloid", "at_minute": 5, "volume_ml": 1000.0, "over_min": 20.0}]}
INCOMPLETA = {"name": "incompleta: oxígeno sin minuto", "steps": [{"kind": "oxygen", "fio2": 0.6}]}


@pytest.fixture(scope="module", autouse=True)
def fisiologia_de_desarrollo():
    """El lector que el taller NO tiene en la aplicación (`TD-493`). `test_e1` comprueba el estado sin él."""
    from phase5_families import workshop_reader
    cw.use_physiology(workshop_reader.reader())
    yield
    cw.use_physiology(None)


@pytest.fixture(scope="module")
def borrador():
    propuesta = {"level": 1, "competency": "R1-04", "specialty": "emergency_medicine"}
    return cw.generate(propuesta, case_id=CASO, family=FAMILIA, template_id=PLANTILLA)


@pytest.fixture(scope="module")
def comparacion(borrador):
    return cw.evolve(borrador, [TEMPRANO, TARDIO, VOLUMEN, INCOMPLETA], mechanism="opioid", minutes=60)


# == A · los puntos de extensión no eligen ninguna magnitud =========================================================
def test_a1_los_cuatro_puntos_dicen_que_leen_que_construyen_y_de_donde_sale_cada_magnitud(comparacion):
    puntos = {item["point"]: item for item in comparacion["extension_points"]}
    assert sorted(puntos) == ["arrival", "disease", "management", "source_control"]
    for item in puntos.values():
        assert item["reads"] and item["builds"] and item["magnitudes_from"] and item["module"]


def test_a2_los_escritores_de_la_enfermedad_son_los_del_NUCLEO_campo_a_campo():
    """El único campo que se toca es el identificador, y hace falta: dos corridas tienen que distinguirse."""
    from clinical_core import bands

    from phase5_families import draft_evolution as de
    for nombre in bands.PROBES:
        suyos, nuestros = bands.PROBES[nombre][3], de.disease_writers(nombre)
        assert len(suyos) == len(nuestros), nombre
        for suyo, nuestro in zip(suyos, nuestros):
            assert type(suyo) is type(nuestro)
            for campo in fields(suyo):
                if campo.name == "id":
                    assert getattr(nuestro, "id") == f"workshop:{nombre}:{getattr(suyo, 'id')}"
                else:
                    assert getattr(nuestro, campo.name) == getattr(suyo, campo.name), (nombre, campo.name)


def test_a3_los_parametros_de_los_escritores_de_manejo_salen_de_la_tabla_declarada_del_nucleo():
    from clinical_core import blood_anchors

    from phase5_families import draft_evolution as de
    tabla = blood_anchors.REFERENCE
    bolsa = de.management_writer("crystalloid", {"at_minute": 5, "volume_ml": 1000.0, "over_min": 20.0})["writer"]
    assert bolsa.effective_ml_per_ml == tabla["crystalloid_effective_ml_per_ml"]
    assert bolsa.transient_share == tabla["crystalloid_transient_share"]
    assert bolsa.leak_tau_min == tabla["crystalloid_leak_tau_min"]
    unidad = de.management_writer("red_cells", {"at_minute": 5, "units": 1.0, "over_min": 30.0})["writer"]
    assert unidad.volume_ml_per_unit == tabla["red_cell_unit_volume_ml"]
    assert unidad.unit_hb_g_dl == tabla["red_cell_unit_hb_g_dl"]
    # y el paso declara la DECISIÓN, no la constante: lo que viene del paso es el volumen, el minuto y la duración
    assert (bolsa.volume_ml, bolsa.start_minute, bolsa.duration_min) == (1000.0, 5, 20.0)


def test_a4_la_magnitud_de_la_enfermedad_se_declara_sintetica_por_el_propio_nucleo():
    from phase5_families import draft_evolution as de
    mecanismos = de.disease_mechanisms()
    assert "synthetic" in mecanismos["haemorrhage"]["what_it_drives"]
    assert all(item["magnitudes_from"].startswith("clinical_core.bands.PROBES") for item in mecanismos.values())


# == B · la enfermedad evoluciona, y sin mecanismo no ===============================================================
def test_b1_con_mecanismo_el_paciente_evoluciona(comparacion):
    assert comparacion["it_ran"] is True
    assert comparacion["the_disease_moves_the_patient"] is True
    assert comparacion["no_management"]["disease_writers"] == 1


def test_b2_el_control_sin_mecanismo_nada_se_mueve(borrador):
    """Lo que el cuarto verbo ya decía de sí mismo, medido aquí para que la comparación no sea un espejismo."""
    sin = cw.evolve(borrador, [], mechanism=None, minutes=60)
    assert sin["it_ran"] is True
    assert sin["no_management"]["disease_writers"] == 0
    assert sin["no_management"]["nothing_moved"] is True
    assert sin["the_disease_moves_the_patient"] is False


def test_b3_un_mecanismo_que_el_nucleo_no_declara_falla_cerrado():
    from phase5_families import draft_evolution as de
    with pytest.raises(KeyError):
        de.disease_writers("un_mecanismo_que_nadie_declaro")


def test_b4_la_familia_hemorragica_tambien_corre_por_el_mismo_punto_de_extension():
    """Sin tocarla: se corre su sonda común sobre un caso del banco, para que el punto no sea de una sola familia."""
    from phase5_families import arrival, draft_evolution as de
    caso = arrival.bank_case("gi_bleed", "gi_bleed_57m")
    corrida = de.course_under(caso, mechanism="haemorrhage", minutes=30)
    assert corrida["it_ran"] is True and corrida["disease_writers"] == 1
    assert corrida["nothing_moved"] is False


# == C · un paso incompleto no se rellena ===========================================================================
def test_c1_un_paso_sin_lo_que_debe_declarar_no_se_construye_y_dice_que_le_falta():
    from phase5_families import draft_evolution as de
    hecho = de.management_writer("oxygen", {"fio2": 0.6})
    assert hecho["writer"] is None and "at_minute" in hecho["gap"]
    assert hecho["magnitudes_from"] is None


def test_c2_una_clase_de_manejo_que_el_nucleo_comun_no_escribe_falla_cerrado():
    from phase5_families import draft_evolution as de
    hecho = de.management_writer("vasopresor_por_objetivo", {"at_minute": 5})
    assert hecho["writer"] is None and "no escribe" in hecho["gap"]


def test_c3_la_alternativa_incompleta_no_cambia_el_curso_y_eso_no_es_empeorarlo(comparacion):
    fila = [row for row in comparacion["alternatives"] if row["name"] == INCOMPLETA["name"]][0]
    assert fila["steps_that_did_not_build"], fila
    assert fila["readings_that_separate_from_no_management"] == []
    assert fila["it_changed_the_course"] is False
    # y lo que se dice de ella es que no se construyó, no que el paciente esté peor
    assert "at_minute" in fila["steps_that_did_not_build"][0]["gap"]


def test_c4_los_pasos_completos_si_se_construyen(comparacion):
    for nombre in (TEMPRANO["name"], TARDIO["name"], VOLUMEN["name"]):
        fila = [row for row in comparacion["alternatives"] if row["name"] == nombre][0]
        assert fila["steps_that_did_not_build"] == [], nombre
        assert comparacion["courses"][nombre]["management_writers"] == 1


# == D · la diferencia, que es el resultado =========================================================================
def test_d1_cada_alternativa_construida_cambia_el_curso(comparacion):
    for nombre in (TEMPRANO["name"], TARDIO["name"], VOLUMEN["name"]):
        fila = [row for row in comparacion["alternatives"] if row["name"] == nombre][0]
        assert fila["it_changed_the_course"] is True, nombre


def test_d2_dos_manejos_distintos_separan_lecturas_distintas(comparacion):
    oxigeno = [row for row in comparacion["alternatives"] if row["name"] == TEMPRANO["name"]][0]
    volumen = [row for row in comparacion["alternatives"] if row["name"] == VOLUMEN["name"]][0]
    assert oxigeno["readings_that_separate_from_no_management"] == ["spo2"]
    assert volumen["readings_that_separate_from_no_management"] == ["crt_s", "dbp", "map", "sbp"]


def test_d3_el_hallazgo_el_oxigeno_temprano_y_el_tardio_acaban_IGUAL(comparacion):
    """Medido, no supuesto: los dos cursos difieren durante el encuentro y coinciden en el minuto 60.

    Es lo que un caso leído sólo al cierre **no** mostraría, y por eso la salida separa las dos preguntas. No es un
    defecto del taller ni una aprobación de nada: es lo que el núcleo escribe hoy para esta clase de manejo.
    """
    solo_al_final = {(row["a"], row["b"]) for row in comparacion["alternatives_that_only_coincide_at_the_end"]}
    assert (TEMPRANO["name"], TARDIO["name"]) in solo_al_final
    # y no es que den el mismo curso entero: durante el encuentro sí se separan
    assert comparacion["alternatives_that_coincide"] == []
    temprano, tardio = comparacion["courses"][TEMPRANO["name"]], comparacion["courses"][TARDIO["name"]]
    assert [row["spo2"] for row in temprano["rows"]] != [row["spo2"] for row in tardio["rows"]]


def test_d4_el_control_la_misma_alternativa_dos_veces_da_el_MISMO_curso_entero(borrador):
    """Sin esto, «coinciden» no mediría nada: hay que ver que de verdad detecta dos cursos iguales."""
    repetida = dict(TEMPRANO, name="la misma, otra vez")
    said = cw.evolve(borrador, [TEMPRANO, repetida], mechanism="opioid", minutes=60)
    assert {(row["a"], row["b"]) for row in said["alternatives_that_coincide"]} == \
        {(TEMPRANO["name"], "la misma, otra vez")}
    assert said["the_alternatives_are_distinguishable"] is False


def test_d5_los_minutos_que_se_piden_son_los_que_corren(borrador):
    said = cw.evolve(borrador, [TEMPRANO], mechanism="opioid", minutes=12)
    assert said["minutes"] == 12
    assert said["no_management"]["rows"][-1]["minute"] == 12


# == E · las fronteras =============================================================================================
def test_e1_sin_lector_el_quinto_verbo_declara_la_ausencia_y_no_corre_nada(borrador):
    cw.use_physiology(None)
    try:
        said = cw.evolve(borrador, [TEMPRANO], mechanism="opioid")
        assert said["it_ran"] is False and said["alternatives"] == []
        assert said["why_it_did_not_run"] == [cw.NO_EVOLUTION]
        assert cw.mechanisms_available()["mechanisms"] == {}
    finally:
        from phase5_families import workshop_reader
        cw.use_physiology(workshop_reader.reader())


def test_e2_el_taller_sigue_sin_importar_el_paquete_de_solo_desarrollo_ni_el_nucleo():
    import pathlib
    fuente = (pathlib.Path(__file__).resolve().parent / "case_workshop.py").read_text(encoding="utf-8")
    for linea in fuente.splitlines():
        texto = linea.strip()
        if texto.startswith(("import ", "from ")):
            assert "phase5_families" not in texto and "clinical_core" not in texto, texto


def test_e3_nada_entra_en_el_banco_oficial(borrador, comparacion):
    import clinical_cases
    del comparacion  # correrlo es el punto: después de evolucionar, el banco sigue igual
    ids = {item["id"] for familia in clinical_cases.FAMILIES.values() for item in familia["variants"]}
    assert CASO not in ids
    assert borrador["case"]["id"] == CASO


def test_e4_el_estado_sigue_sin_autorizar_nada(comparacion):
    assert comparacion["state"] == cw.STATES[3]
    assert comparacion["no_state_authorizes"] == cw.NO_STATE_AUTHORIZES
    assert "no lo inscribe" in comparacion["nothing_is_registered_in_the_bank"]
    assert "no valida clínicamente" in comparacion["a_run_does_not_validate"]


# == F · esto no es un puntaje =====================================================================================
_PALABRAS = ("score", "puntaje", "ranking", "calificaci", "aprobado", "reprobado", "nota ", "percent")


def test_f1_ninguna_palabra_de_puntaje_viaja_en_la_salida(comparacion):
    def recorrer(value, path=""):
        if isinstance(value, dict):
            for key, item in value.items():
                assert not any(word in str(key).lower() for word in _PALABRAS), f"{path}.{key}"
                recorrer(item, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for i, item in enumerate(value):
                recorrer(item, f"{path}[{i}]")
        elif isinstance(value, str):
            assert not any(word in value.lower() for word in _PALABRAS), f"{path}: {value}"
    recorrer(comparacion)


def test_f2_la_comparacion_no_ordena_ni_recomienda_una_alternativa(comparacion):
    """Dice qué separa a cada una; no dice cuál es mejor, y no hay ningún campo donde pudiera decirlo."""
    claves = set(comparacion["alternatives"][0])
    assert not {"best", "better", "worse", "rank", "recommended"} & claves
    nombres = [row["name"] for row in comparacion["alternatives"]]
    assert nombres == [TEMPRANO["name"], TARDIO["name"], VOLUMEN["name"], INCOMPLETA["name"]]
