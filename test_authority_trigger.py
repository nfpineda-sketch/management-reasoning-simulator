"""`TD-2408`: las pruebas del disparador de `NO_AUTHORITY_OWNS_THESE_VALUES`.

Lo que protegen: que el disparador vigente **contesta desde la ruta de revisión** y no desde ninguna fuente de
autoridad, y que sustituirlo hoy pondría una frase **falsa** donde hoy hay silencio, porque la autoridad se concede
por caso y la mayoría de las trayectorias vivas no trae caso.

Ninguna de estas pruebas cambia el disparador, ni regenera ni reescribe ningún registro.
"""
from __future__ import annotations

import test_authority_trigger_analysis as an


def test_a1_la_medicion_no_se_denuncia_a_si_misma():
    assert an.problems() == []


def test_a2_el_disparador_contesta_desde_la_ruta_de_revision():
    """La causa raíz, medida por AST sobre la condición del `if` y no sobre el texto del módulo.

    Un comentario que hablara de autoridad no contaría, y mover la condición a otra variable tampoco la escondería:
    lo que se lee es la expresión que decide la emisión.
    """
    reading = an.the_trigger_answers_from_the_route()
    assert reading["conditions"] == ["not trajectory.get('route')"]
    assert reading["string_keys_in_the_condition"] == ["route"]
    assert reading["it_reads_the_route"] is True
    assert reading["it_reads_any_authority_source"] is False


def test_a3_la_autoridad_se_lee_de_su_concesion_y_es_por_caso():
    """Y es por caso, que es lo que hace que la sustitución necesite un caso por trayectoria."""
    authority = an.declared_authority()
    assert authority["family"] == "gi_bleed"
    assert authority["cases"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert authority["domain"] == ("sbp", "dbp", "map")
    # y la autoridad de producción sigue apagada: la frase silenciada es verdadera
    assert authority["runtime_authority_constant"] is False


def test_a4_el_candidato_distingue_no_poseer_de_poseer_una_parte():
    """Las dos direcciones del candidato, sobre los casos que la concesión nombra y sobre los que no."""
    for case in an.declared_authority()["cases"]:
        assert an.candidate_limitation(case) == an.CANDIDATE_PARTIAL
        owned = an.what_the_authority_owns(case)
        assert owned["an_authority_owns_some_of_its_values"] is True
        assert owned["the_domain_it_owns"] == ("sbp", "dbp", "map")
    for case in ("opioid_35m", "trauma_limb_hemorrhage_27m", "acs_70f_left_main", None):
        assert an.candidate_limitation(case) == an.TODAY, case
        assert an.what_the_authority_owns(case)["the_domain_it_owns"] == ()


def test_a5_la_ruta_silencia_una_afirmacion_que_sigue_siendo_cierta():
    """El tamaño medido del defecto, sobre las trayectorias vivas: 46 silenciadas, ninguna dicha de más."""
    counted = an.where_the_two_triggers_disagree()
    assert counted["how_many"]["the_route_silences_a_true_statement"] == 46
    assert counted["how_many"]["the_route_states_it_too_broadly"] == 0
    assert counted["how_many"]["they_agree"] == 35
    assert counted["nothing_was_regenerated"] is True
    # y donde coinciden es exactamente donde no hay ruta: los tres conjuntos sin página
    silenciadas = {counted["trajectories"][key]["set_file"]
                   for key in counted["by_kind"]["the_route_silences_a_true_statement"]}
    acordes = {counted["trajectories"][key]["set_file"] for key in counted["by_kind"]["they_agree"]}
    assert silenciadas & acordes == set(), "un conjunto no puede estar en los dos lados"
    assert all(counted["trajectories"][key]["route"] == []
               for key in counted["by_kind"]["they_agree"])
    assert all(counted["trajectories"][key]["route"] != []
               for key in counted["by_kind"]["the_route_silences_a_true_statement"])


def test_a6_sustituir_el_disparador_hoy_pondria_una_frase_falsa_donde_hay_silencio():
    """Por qué la deuda **no** se cierra cambiando el disparador, medido y no argumentado.

    La autoridad es por caso y 56 de las 81 trayectorias vivas no traen caso. De esas, 30 pertenecen a conjuntos que
    sí declaran un caso en otro sitio --`audit.cases` en plural y `audit.case_id` en singular--, así que un disparador
    que leyera sólo `case_id` diría «ninguna autoridad posee estas variables» en las veinte trayectorias de la etapa
    3B y en las diez de la traza de manejo, que son precisamente las dos familias donde la autoridad viva de
    desarrollo **sí** posee la presión.
    """
    census = an.cases_a_trigger_would_need()
    assert census["live_trajectories"] == 81
    assert census["carry_a_case"] == 25
    assert census["carry_no_case"] == 56
    assert census["of_those_the_set_declares_a_case_somewhere"] == 30
    assert census["of_those_nothing_declares_a_case"] == 26
    assert census["the_trigger_cannot_be_replaced_until_the_case_is_declared"] is True
    # las dos formas en que un conjunto declara el caso fuera del ítem, medidas y no supuestas
    shapes = census["sets_by_shape"]
    assert shapes["PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"]["declares_audit_cases"] == \
        ["gi_bleed_57m", "gi_bleed_72f"]
    assert shapes["PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json"]["declares_audit_case_id"] == "gi_bleed_57m"
    # y los cuatro conjuntos vivos donde no hay caso en ninguna parte
    sin_caso = sorted(name for name, shape in shapes.items()
                      if not shape["declares_audit_cases"] and not shape["declares_audit_case_id"]
                      and name not in ("PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json",
                                       "PHASE3_FACULTY_TRAJECTORY_REVIEW_SET.json"))
    assert sin_caso == ["PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json",
                        "PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET.json",
                        "PHASE3_JOINT_REGION_V1_FACULTY_REREVIEW_SET.json",
                        "PHASE3_NOREPINEPHRINE_TITRATION_V1_REVIEW_SET.json"]


def test_a7_el_registro_sellado_sigue_diciendo_la_frase_y_no_se_toca():
    """Y lo que está sellado sigue sellado: las 18 del opioide la traen, y esta línea no regenera nada.

    Importa porque el síntoma publicado de la deuda --«dejó de aparecer trayectoria por trayectoria»-- **no** se
    reproduce sobre el registro: el V1 y el V2 la traen en las 18. Lo que falla es el disparador, no el archivo.
    """
    import json
    import pathlib
    for name in ("PHASE10_TRAJECTORY_REVIEW_PACKAGE_V1.json", "PHASE10_TRAJECTORY_REVIEW_PACKAGE_V2.json"):
        record = json.loads((pathlib.Path("docs/revision") / name).read_text(encoding="utf-8"))
        ids = [item["id"] for trajectory in record["trajectories"] for item in trajectory["cannot_conclude"]]
        assert ids.count(an.TODAY) == len(record["trajectories"]) == 18, name


def test_a8_esta_capa_no_escribe_nada_en_el_arbol():
    import ast
    import pathlib
    for name in ("test_authority_trigger_analysis.py", "test_authority_trigger.py"):
        tree = ast.parse(pathlib.Path(name).read_text(encoding="utf-8"))
        escrituras = [node.func.attr for node in ast.walk(tree)
                      if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                      and node.func.attr in ("write_text", "write_bytes", "mkdir", "unlink", "seal", "write")]
        assert escrituras == [], (name, escrituras)
