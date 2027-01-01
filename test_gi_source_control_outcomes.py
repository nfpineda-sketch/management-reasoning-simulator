"""C-D6 y C-D17: la capa importable de los cinco desenlaces, y las tres cosas que el control de la fuente NO es.

Lo que protege:
  * que los cinco desenlaces se declaren **una sola vez**, en `source_control_outcomes`, y que los dos arneses que
    antes los declaraban ahora los **lean**, con las mismas cifras que publicaron;
  * que la capa **no imponga ninguna probabilidad de éxito**: un desenlace es del escenario, que lo nombra;
  * que los cuatro que el mandato pide diferenciar —completo, parcial, fallido y resangrado— se distingan por la
    **forma del calendario** y no por prosa;
  * que una hemostasia completa represente el cese de **la pérdida correspondiente** y no del sangrado entero;
  * que controlar la fuente **no** sea reponer el volumen ni recuperar la perfusión, medido en minutos distintos;
  * que el laboratorio lea la capa y que leerla no sea correr el estudio.

Lo que NO protege: ninguna constante está calibrada, la compuerta sigue apagada por omisión y **ninguna persona
docente** ha revisado ninguna trayectoria de control de la fuente.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import candidate_lab.source_effect as lab
import source_control_outcomes as outcomes
import test_gi_source_control_closure as cl
import test_gi_source_control_stages as stages

RAIZ = pathlib.Path(__file__).resolve().parent
CASES = cl.CASES

#: Las cifras que los dos arneses PUBLICARON antes de mudarse, copiadas del documento que las publicó
#: (`docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §5 y la tabla de desenlaces de la vía de etapas). Son la referencia
#: independiente: si la mudanza hubiera cambiado un número, esta tabla lo caza sin tener que confiar en el código
#: que se movió.
AS_PUBLISHED = {
    "SUCCESSFUL_HAEMOSTASIS": {"bleeding_after": 0.10, "rebleeds_after_min": None, "schedule": ((0, 0.10),)},
    "PARTIAL_HAEMOSTASIS": {"bleeding_after": 0.40, "rebleeds_after_min": None, "schedule": ((0, 0.40),)},
    "FAILED_HAEMOSTASIS": {"bleeding_after": 1.00, "rebleeds_after_min": None, "schedule": ((0, 1.00),)},
    "REBLEEDING_AFTER_HAEMOSTASIS": {"bleeding_after": 0.10, "rebleeds_after_min": 45,
                                     "schedule": ((0, 0.10), (45, 1.00))},
    "REBLEEDING_THEN_REPEAT_HAEMOSTASIS": {"bleeding_after": 0.10, "rebleeds_after_min": 45,
                                           "schedule": ((0, 0.10), (45, 1.00), (65, 0.10))},
}


# == a · una sola declaración, con las mismas cifras ==============================================================
def test_a1_los_cinco_desenlaces_reproducen_las_cifras_publicadas():
    assert outcomes.OUTCOME_NAMES == tuple(AS_PUBLISHED)
    for name, published in AS_PUBLISHED.items():
        row = outcomes.declaration(name)
        assert row["bleeding_after"] == published["bleeding_after"], name
        assert row["rebleeds_after_min"] == published["rebleeds_after_min"], name
        assert outcomes.schedule_of(name) == published["schedule"], name


def test_a2_los_dos_arneses_leen_la_capa_en_vez_de_declararla():
    """La vía de etapas es una VISTA de los cuatro primeros; el cierre lee los cinco. Ninguno los copia."""
    assert tuple(stages.OUTCOME_NAMES) == outcomes.OUTCOME_NAMES[:4]
    for name in stages.OUTCOME_NAMES:
        assert dict(stages.OUTCOMES[name]) == outcomes.stage_declaration(name), name
    assert cl.OUTCOME_NAMES == outcomes.OUTCOME_NAMES
    assert cl.REPEAT == outcomes.REPEAT and cl.GATE == outcomes.GATE
    assert cl.EVIDENCE is outcomes.EVIDENCE
    # Y la tabla literal ya no está en ninguno de los dos: si volviera, habría dos declaraciones otra vez.
    for module in ("test_gi_source_control_stages.py", "test_gi_source_control_closure.py"):
        source = (RAIZ / module).read_text(encoding="utf-8")
        assert "\"bleeding_after\": 0.40" not in source, module
        assert "\"rebleeds_after_min\": 45" not in source, module


def test_a3_la_vista_de_cuatro_campos_rechaza_el_quinto():
    with pytest.raises(outcomes.NotADeclaredOutcome):
        outcomes.stage_declaration(outcomes.REPEAT)
    with pytest.raises(outcomes.NotADeclaredOutcome):
        outcomes.declaration("SOMETHING_ELSE")
    with pytest.raises(outcomes.NotADeclaredOutcome):
        outcomes.fraction_at(outcomes.SUCCESSFUL, -1)


def test_a4_cada_fila_tiene_los_cinco_campos_y_la_evidencia_su_clase():
    for name in outcomes.OUTCOME_NAMES:
        row = outcomes.declaration(name)
        assert sorted(row) == ["bleeding_after", "bleeding_after_repeat", "means", "rebleeds_after_min",
                               "repeat_after_rebleeding_min"], name
        assert str(row["means"]).strip()
    for key, row in outcomes.EVIDENCE.items():
        assert row["class"] in (outcomes.PUBLISHED, outcomes.MODELLED), key
        assert str(row["says"]).strip() and str(row["source"]).strip()
    # Y la fila que la vía de etapas publicó NO se duplicó al mudarse.
    assert set(outcomes.EVIDENCE) & set(stages.EVIDENCE) == set()


# == b · ninguna probabilidad universal de éxito ==================================================================
def test_b1_no_hay_azar_ni_tasa_de_exito_en_la_capa():
    assert outcomes.no_probability_problems() == []
    assert outcomes.EVIDENCE["no_universal_success_probability"]["class"] == outcomes.MODELLED


def test_b2_el_detector_de_azar_muerde():
    """Una ausencia hay que medirla, y un detector que no muerde no la mide: se le da una fuente con azar."""
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        probe = pathlib.Path(folder) / "probe.py"
        probe.write_text("import random\nsuccess_rate = 0.85\nx = random.choice([1, 2])\n", encoding="utf-8")
        found = outcomes.no_probability_problems(probe)
    kinds = sorted({row["que"] for row in found})
    assert kinds == ["IMPORTA_UN_MODULO_DE_AZAR", "NOMBRA_UNA_TASA_O_UN_SORTEO"], found
    names = sorted({row["nombre"] for row in found})
    assert "random" in names and "success_rate" in names, names


def test_b3_un_desenlace_es_del_escenario_que_lo_nombra():
    """Pedir un desenlace que nadie nombró falla cerrado: no hay ninguno por omisión ni ninguno sorteado."""
    with pytest.raises(outcomes.NotADeclaredOutcome):
        outcomes.schedule_of("")
    assert outcomes.OUTCOME_NAMES and all(outcomes.schedule_of(name)[0][0] == 0 for name in outcomes.OUTCOME_NAMES)


# == c · los cuatro que el mandato pide diferenciar, distinguidos por la FORMA ====================================
def test_c1_completo_parcial_fallido_y_resangrado_tienen_cuatro_formas_distintas():
    shapes = {name: (outcomes.segments(name), outcomes.schedule_of(name)[0][1],
                     outcomes.schedule_of(name)[-1][1]) for name in outcomes.OUTCOME_NAMES}
    four = [outcomes.SUCCESSFUL, outcomes.PARTIAL, outcomes.FAILED, outcomes.REBLEEDING]
    assert len({shapes[name] for name in four}) == 4, shapes
    assert outcomes.segments(outcomes.SUCCESSFUL) == outcomes.segments(outcomes.PARTIAL) == 1
    assert outcomes.segments(outcomes.REBLEEDING) == 2 and outcomes.segments(outcomes.REPEAT) == 3
    # El fallido es el único cuya fracción no baja nunca.
    assert outcomes.fraction_at(outcomes.FAILED, 0) == 1.0
    assert all(outcomes.fraction_at(name, 0) < 1.0 for name in outcomes.OUTCOME_NAMES if name != outcomes.FAILED)
    # Y el resangrado es el único que vuelve a 1,0 y no baja otra vez.
    assert outcomes.fraction_at(outcomes.REBLEEDING, 45) == 1.0
    assert outcomes.fraction_at(outcomes.REPEAT, 65) == 0.10
    for name in outcomes.OUTCOME_NAMES:
        assert outcomes.OUTCOME_SHAPE[name].strip()


def test_c2_una_hemostasia_completa_cesa_la_perdida_correspondiente_y_no_el_sangrado_entero():
    """La prohibición del mandato, en la cifra: el desenlace completo deja la fracción residual de la familia."""
    assert outcomes.fraction_at(outcomes.SUCCESSFUL, 0) == 0.10
    assert outcomes.fraction_at(outcomes.SUCCESSFUL, 0) > 0.0
    assert "fracción residual que la familia ya declara" in outcomes.declaration(outcomes.SUCCESSFUL)["means"]
    assert any("no es el paciente curado" in item for item in outcomes.WHAT_AN_OUTCOME_IS_NOT)


def test_c3_un_procedimiento_que_nunca_ocurrio_no_es_uno_que_fallo():
    assert any("nunca ocurrió no es un procedimiento que falló" in item
               for item in outcomes.WHAT_AN_OUTCOME_IS_NOT)


# == d · controlar la fuente no es reponer el volumen ni recuperar la perfusión ===================================
def _three_minutes(case_id: str, outcome_name: str = outcomes.SUCCESSFUL) -> dict:
    """Los tres minutos que el mandato pide no confundir, medidos sobre la MISMA corrida.

    No se elige ningún umbral: se leen los extremos que la propia serie produce —cuándo baja la fracción, cuándo el
    volumen llega a su máximo y cuándo el lactato llega a su pico—, que es lo que separa las tres cosas sin declarar
    ninguna cifra de «recuperado».
    """
    found = cl.series(case_id, outcome_name)
    rows = found["minutes"]
    controlled = next(row["minute"] for row in rows
                      if row["bleeding_fraction"] is not None and float(row["bleeding_fraction"]) < 1.0)
    return {"case_id": case_id, "performed_at": int(found["performed_at"]),
            "the_source_was_controlled_at": int(controlled),
            "the_volume_peaked_at": int(max(rows, key=lambda row: row["volume_ml"])["minute"]),
            "the_capillary_refill_was_best_at": int(min(rows, key=lambda row: row["crt_s"])["minute"]),
            "the_lactate_peaked_at": int(max(rows, key=lambda row: row["lactate"])["minute"]),
            "at_the_control": next(row for row in rows if row["minute"] == controlled)}


@pytest.mark.parametrize("case_id", CASES)
def test_d1_el_control_el_volumen_y_la_perfusion_ocurren_en_minutos_distintos(case_id):
    found = _three_minutes(case_id)
    assert found["the_source_was_controlled_at"] == found["performed_at"]
    # El volumen llega a su máximo DESPUÉS del control, y lo hace la reanimación, no la hemostasia.
    assert found["the_volume_peaked_at"] > found["the_source_was_controlled_at"], found
    # Y el lactato sigue subiendo mucho después: la perfusión se recupera más tarde que la fuente se controla.
    assert found["the_lactate_peaked_at"] > found["the_source_was_controlled_at"], found
    assert found["the_lactate_peaked_at"] > found["the_volume_peaked_at"], found
    assert len({found["the_source_was_controlled_at"], found["the_volume_peaked_at"],
                found["the_lactate_peaked_at"]}) == 3, found


@pytest.mark.parametrize("case_id", CASES)
def test_d2_en_el_minuto_del_control_el_paciente_no_esta_repuesto_ni_perfundido(case_id):
    found = _three_minutes(case_id)
    at = found["at_the_control"]
    assert float(at["crt_s"]) > 2.0, at          # el relleno capilar sigue alargado
    assert float(at["lactate"]) > 2.0, at        # y el lactato sigue alto
    assert float(at["bleeding_fraction"]) == 0.10


# == e · el laboratorio lee la capa, y leerla no es correrla ======================================================
def test_e1_el_laboratorio_lee_los_cinco_nombres_y_sus_calendarios_de_la_capa():
    assert lab.THE_FIVE_OUTCOMES is outcomes.OUTCOME_NAMES
    found = lab.the_five_outcomes()
    assert found["the_five"] == list(outcomes.OUTCOME_NAMES)
    assert sorted(found["the_schedule_of_each"]) == sorted(outcomes.OUTCOME_NAMES)
    for name, plan in found["the_schedule_of_each"].items():
        assert [tuple(item) for item in plan] == list(outcomes.schedule_of(name)), name
    assert found["why_none_of_them_is_the_patients"] == outcomes.authority_problems()
    assert found["an_outcome_is_not"] == list(outcomes.WHAT_AN_OUTCOME_IS_NOT)


def test_e2_leer_el_calendario_no_es_correr_el_estudio():
    """El laboratorio sigue sin nombrar la compuerta y sin importar el arnés que corre el estudio."""
    source = (RAIZ / "candidate_lab" / "source_effect.py").read_text(encoding="utf-8")
    assert outcomes.GATE not in source
    assert "test_gi_source_control" not in source
    assert lab.THE_ONE_THE_LAB_CAN_SHOW == outcomes.SUCCESSFUL
    # Y el motivo del quinto ya no dice la mitad que dejó de ser cierta.
    why = lab.WHY_THE_OTHER_FOUR_HAVE_NO_OBSERVABLE[outcomes.REPEAT]
    assert "reading it is not running it" in why and "faculty decision" in why


def test_e3_tener_capa_importable_no_es_tener_autoridad():
    problems = outcomes.authority_problems()
    assert len(problems) == len(outcomes.AUTHORITY_BLOCKERS) == 5
    for blocker in outcomes.AUTHORITY_BLOCKERS:
        assert any(item.startswith(blocker) for item in problems), blocker
    assert outcomes.CLINICALLY_APPROVED is False
    assert outcomes.READ_BY_ANY_REGISTERED_ADAPTER is False
    assert outcomes.REVIEWED_BY_FACULTY is False


def test_e4_la_capa_no_importa_nada_del_repositorio():
    source = (RAIZ / "source_control_outcomes" / "__init__.py").read_text(encoding="utf-8")
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add(str(node.module or "").split(".")[0])
    assert names == {"__future__", "types", "typing", "ast", "pathlib"}, names
    assert "import clinical_core" not in source and "from clinical_core" not in source
