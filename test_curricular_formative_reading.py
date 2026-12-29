"""Las pruebas de la aprobación del marco de Medicina de Urgencia para lectura formativa, y del momento educativo
en que esa lectura puede verse. Cada aserción con su control.

Lo que protegen, en orden de importancia:

* **A** · que la aprobación sea una **decisión** con su firma y su procedencia versionadas, y que el registro la
  honre por las mismas reglas que ya tenía, sin relajar ninguna;
* **B** · que la segunda decisión **no** se siga de la primera: evaluación sumativa y certificación de competencias
  siguen sin conceder, y ningún programa provisional entra;
* **C** · que la procedencia esté **ligada a su evidencia**, de modo que un marco distinto exija una sucesora;
* **D** · que `curricular_registry.emergency_medicine()` siga siendo el de antes, y por tanto que ninguna guarda
  existente cambie de respuesta;
* **E** · el momento educativo: las dos mitades de la condición del mandato, cada una con su negativa propia;
* **F** · la contradicción con la escalera de seis etapas, **medida y no resuelta**.
"""
from __future__ import annotations

import pytest

import curricular_program as cp
import curricular_registry as cr
from curricular_chain import formative_grant as fg
from curricular_chain import moment as mo


# -- A. la aprobación es una decisión, con firma y procedencia ------------------------------------------------
def test_a1_el_registro_honra_la_aprobacion_de_lectura_formativa():
    program = fg.granted_program()
    assert cr.approval_of(program) == cr.APPROVED_FOR_FORMATIVE_READING
    assert cr.may_be_read_formatively(program) is True


def test_a2_la_decision_lleva_los_cinco_campos_y_la_evidencia_de_su_nivel():
    """No se relaja ninguna regla del registro: se suministran las que ya exigía."""
    for campo in cr.APPROVAL_DECISION_FIELDS:
        assert str(fg.DECISION.get(campo) or "").strip(), campo
    for campo in cr.APPROVAL_DECISION_EVIDENCE[cr.APPROVED_FOR_FORMATIVE_READING]:
        assert str(fg.DECISION["evidence"].get(campo) or "").strip(), campo
    validada = cr.approval_decision_of(fg.granted_program())
    assert validada is not None and validada["grants"] == cr.APPROVED_FOR_FORMATIVE_READING


@pytest.mark.parametrize("campo", list(cr.APPROVAL_DECISION_FIELDS))
def test_a3_control_quitar_un_campo_de_la_decision_la_deja_sin_aprobacion(campo):
    """Control de `test_a2`: si el registro honrara una decisión incompleta, cumplir sus campos no significaría
    nada. Se quita uno cada vez y la aprobación tiene que caerse entera."""
    program = fg.granted_program()
    mutilada = {clave: valor for clave, valor in program["approval_decision"].items() if clave != campo}
    assert cr.approval_of({**program, "approval_decision": mutilada}) == cr.NOT_APPROVED


@pytest.mark.parametrize("campo", list(cr.APPROVAL_DECISION_EVIDENCE[cr.APPROVED_FOR_FORMATIVE_READING]))
def test_a4_control_quitar_una_evidencia_del_nivel_la_deja_sin_aprobacion(campo):
    program = fg.granted_program()
    decision = dict(program["approval_decision"])
    decision["evidence"] = {clave: valor for clave, valor in decision["evidence"].items() if clave != campo}
    assert cr.approval_of({**program, "approval_decision": decision}) == cr.NOT_APPROVED


def test_a5_la_firma_es_versionada_y_dice_sobre_que_se_concedio():
    firma = fg.signature()
    assert firma["grant_id"] == fg.GRANT_ID and firma["grant_id"].endswith("_V1")
    assert firma["version"] == fg.VERSION
    assert firma["granted_over_digest"] == fg.provenance_digest()
    assert len(firma["granted_over_digest"]) == 64
    for campo in ("decision_id", "decided_on", "decided_by", "scope", "grants", "audience", "when_it_is_shown"):
        assert firma.get(campo), campo


def test_a6_el_cuando_nombra_una_regla_y_no_una_promesa_en_prosa():
    """El campo `when_it_is_shown` que el nivel formativo exige apunta a la regla que de verdad lo decide."""
    assert fg.WHEN_IT_IS_SHOWN == "curricular_chain.moment.may_show_now"
    assert callable(mo.may_show_now)
    assert fg.DECISION["evidence"]["when_it_is_shown"] == fg.WHEN_IT_IS_SHOWN


def test_a7_la_procedencia_cita_los_documentos_que_este_repositorio_verifico():
    import competency_mapping
    procedencia = fg.provenance()
    assert set(procedencia["documents"]) == set(competency_mapping.SOURCES)
    assert procedencia["documents"] == {name: dict(src) for name, src in competency_mapping.SOURCES.items()}
    assert procedencia["document_state"] == cp.VERIFIED
    assert procedencia["verified_by"] == "competency_mapping.SOURCES"
    assert len(procedencia["competencies"]) == 11, procedencia["competencies"]


def test_a8_la_procedencia_dice_que_deja_fuera_y_por_que():
    """Lo que excluye importa más que lo que cubre: atar la aprobación a una de las dos lecturas de `TD-531`
    sería elegir en silencio entre dos fuentes."""
    excluye = fg.provenance()["excludes"]
    assert len(excluye) >= 3
    assert any("TD-531" in razon for razon in excluye.values())
    assert any("conteos" in clave for clave in excluye)


# -- B. la segunda decisión no se sigue de la primera -----------------------------------------------------------
def test_b1_la_aprobacion_formativa_no_concede_evaluacion_de_competencia():
    program = fg.granted_program()
    assert cr.may_assess_competence(program) is False
    assert cr.may_be_used_with_residents(program) is False
    assert cr.APPROVED_AS_ASSESSMENT_INSTRUMENT in fg.DOES_NOT_GRANT


def test_b2_la_decision_lo_dice_en_sus_propias_palabras():
    assert "sin conceder evaluación sumativa ni certificación de competencias" in fg.AS_WORDED
    assert "no es aprobación como instrumento de evaluación sumativa" in fg.DECISION["what_it_is_not"].lower()


def test_b3_control_una_decision_que_concediera_el_otro_nivel_cambiaria_la_respuesta():
    """Control de `test_b1`: la diferencia tiene que venir de lo que la decisión concede, no de que el registro
    nunca diga que sí."""
    program = fg.granted_program()
    decision = dict(program["approval_decision"])
    decision["grants"] = cr.APPROVED_AS_ASSESSMENT_INSTRUMENT
    decision["evidence"] = {"program_id": cr.EMERGENCY_MEDICINE, "instrument_properties": "x",
                            "appeal_process": "y"}
    hipotetico = {**program, "approval_decision": decision, "approval": cr.APPROVED_AS_ASSESSMENT_INSTRUMENT}
    assert cr.may_assess_competence(hipotetico) is True, "el control no mueve lo que dice mover"


def test_b4_los_dos_programas_provisionales_siguen_fuera():
    """Interna y Hospital Medicine siguen provisionales y la capa de lectura las sigue rechazando."""
    for clave, program in cr.programs().items():
        if clave == cr.EMERGENCY_MEDICINE:
            continue
        assert program["document_state"] == cp.PROVISIONAL, clave
        assert cr.may_read_evidence(program) is False, clave
        assert cr.may_be_read_formatively(program) is False, clave
        with pytest.raises(cp.ProgramError):
            cr.framework_for(program, level=1)


def test_b5_la_aprobacion_no_alcanza_a_ningun_otro_programa():
    """La decisión nombra un programa y sólo uno: copiarla a otro no concede nada ahí."""
    otro = cr.internal_medicine()
    assert cr.approval_of({**otro, "approval_decision": dict(fg.DECISION)}) == cr.NOT_APPROVED


# -- C. la procedencia está ligada a su evidencia ----------------------------------------------------------------
def test_c1_hoy_no_hace_falta_ninguna_sucesora():
    sucesor = fg.successor_needed()
    assert sucesor["needed"] is False and sucesor["why"] is None
    assert sucesor["today"] == fg.GRANTED_OVER_DIGEST


def test_c2_el_digesto_se_recalcula_y_no_se_lee_de_un_campo():
    """Dos llamadas dan lo mismo, y el material que entra es inspeccionable."""
    assert fg.provenance_digest() == fg.provenance_digest()
    material = fg._provenance_material()
    assert len(material) == 4
    assert isinstance(material[0], dict) and material[0], "los documentos no entraron en el digesto"
    assert material[1] and material[1] != "None", "la versión del mapeo no entró"


def test_c3_control_un_marco_distinto_exige_una_sucesora_y_la_concesion_falla_cerrado(monkeypatch):
    """La garantía que importa: una aprobación viva sobre un marco distinto del que se aprobó no es la misma
    aprobación. Se cambia el digesto de la concesión y `granted_program` tiene que levantar."""
    monkeypatch.setattr(fg, "GRANTED_OVER_DIGEST", "0" * 64)
    assert fg.successor_needed()["needed"] is True
    with pytest.raises(fg.GrantError) as exc:
        fg.granted_program()
    assert "no es la misma aprobación" in str(exc.value)


def test_c4_control_un_documento_sin_verificar_tumba_la_concesion(monkeypatch):
    """Una aprobación de lectura formativa no sobrevive a su propia fuente."""
    original = cr.emergency_medicine

    def sin_verificar():
        return {**original(), "document_state": cp.NOT_VERIFIED}

    monkeypatch.setattr(cr, "emergency_medicine", sin_verificar)
    with pytest.raises(fg.GrantError) as exc:
        fg.granted_program()
    assert "no está verificado" in str(exc.value)


def test_c5_control_una_decision_que_nombra_otro_programa_tumba_la_concesion(monkeypatch):
    monkeypatch.setitem(fg.DECISION, "scope", "OTRO_PROGRAMA")
    with pytest.raises(fg.GrantError) as exc:
        fg.granted_program()
    assert "la decisión nombra" in str(exc.value)


# -- D. el registro no se tocó -----------------------------------------------------------------------------------
def test_d1_emergency_medicine_sigue_sin_aprobacion():
    """La aprobación es «en el entorno correspondiente»: un programa usado fuera de él no la lleva, y por eso
    todas las guardas que afirman que nada está aprobado siguen verdes sin tocarlas."""
    program = cr.emergency_medicine()
    assert "approval_decision" not in program
    assert cr.approval_of(program) == cr.NOT_APPROVED
    assert cr.may_be_read_formatively(program) is False
    assert cr.may_assess_competence(program) is False


def test_d2_ninguno_de_los_programas_del_registro_esta_aprobado():
    """La misma afirmación que `test_integration_cost` hace, comprobada aquí para que su cambio se vea en los dos
    sitios si alguna vez cambia."""
    programas = cr.programs()
    assert not any(cr.may_be_read_formatively(program) for program in programas.values())
    assert not any(cr.may_assess_competence(program) for program in programas.values())


def test_d3_la_concesion_no_muta_el_programa_del_registro():
    antes = cr.emergency_medicine()
    fg.granted_program()
    assert cr.emergency_medicine() == antes


def test_d4_el_alcance_de_uso_de_desarrollo_sigue_como_estaba():
    """`FD-CURR4-01` concedió un alcance de USO, que no es un nivel de aprobación. La aprobación de hoy no lo
    toca y los dos siguen contestando a sus propias preguntas."""
    program = cr.emergency_medicine()
    assert cr.use_scope_of(program) == cr.DEVELOPMENT_FORMATIVE_USE
    assert cr.use_scope_of(fg.granted_program()) == cr.DEVELOPMENT_FORMATIVE_USE
    assert cr.may_be_used_for_synthetic_cases(fg.granted_program()) is True


# -- E. el momento educativo -------------------------------------------------------------------------------------
# Los intentos se escriben como el ALMACÉN los guarda —la sesión bajo `payload`—, para que `test_e6` pueda
# comparar con `clinical_trace_store._finalized` sobre exactamente el mismo dato y no sobre uno parecido.
ABIERTO = {"status": "active", "payload": {"session": {}}}
CERRADO = {"status": "completed", "payload": {"session": {}}}
REFLEXIONADO = {"status": "completed", "payload": {"session": {"review_completed": True}}}


def test_e1_durante_el_encuentro_no_se_muestra_y_la_razon_es_el_razonamiento_inicial():
    veredicto = mo.may_show_now(ABIERTO, approved=True)
    assert veredicto["may_show"] is False
    assert veredicto["refusals"] == (mo.WOULD_CONTAMINATE_THE_REASONING,)
    assert "ya no es lo que pensó" in veredicto["why"][0]


def test_e2_cerrado_y_sin_reflexion_tampoco_y_la_razon_es_la_otra_mitad():
    """La distinción que el mandato pide no perder: contaminar el razonamiento y contaminar la reflexión son dos
    cosas, y cada una tiene su negativa."""
    veredicto = mo.may_show_now(CERRADO, approved=True)
    assert veredicto["may_show"] is False
    assert veredicto["refusals"] == (mo.WOULD_CONTAMINATE_THE_REFLECTION,)
    assert veredicto["refusals"] != mo.may_show_now(ABIERTO, approved=True)["refusals"]


def test_e3_tras_la_reflexion_del_residente_si_se_muestra():
    veredicto = mo.may_show_now(REFLEXIONADO, approved=True)
    assert veredicto["may_show"] is True and veredicto["refusals"] == ()
    assert veredicto["moment"] == mo.AFTER_THE_REFLECTION


def test_e4_las_dos_condiciones_son_necesarias_y_ninguna_basta():
    """El momento correcto sobre un marco sin aprobar es una negativa igual de dura, y la aprobación sin el
    momento también."""
    assert mo.may_show_now(REFLEXIONADO, approved=False)["refusals"] == (mo.NOT_APPROVED,)
    assert mo.may_show_now(ABIERTO, approved=False)["may_show"] is False
    assert len(mo.may_show_now(ABIERTO, approved=False)["refusals"]) == 2


def test_e5_falla_cerrado_ante_un_intento_que_no_dice_nada():
    """La ausencia de la marca de revisión no se lee como revisión hecha, y un intento vacío no es un encuentro."""
    assert mo.moment_of(None) == mo.NO_ENCOUNTER
    assert mo.moment_of({}) == mo.NO_ENCOUNTER
    assert mo.moment_of({"status": "completed"}) == mo.CLOSED_REFLECTION_PENDING
    assert mo.moment_of({"status": "completed", "payload": {"session": {"review_completed": "yes"}}}) == \
        mo.CLOSED_REFLECTION_PENDING
    # y la sesión suelta, como la tiene la aplicación mientras el encuentro corre, da el MISMO momento
    assert mo.moment_of({"status": "completed", "session": {"review_completed": True}}) == mo.AFTER_THE_REFLECTION
    assert mo.may_show_now({}, approved=True)["refusals"] == (mo.NOTHING_TO_READ,)


def test_e6_lee_los_mismos_dos_campos_que_el_almacen_del_registro():
    """No se inventa un criterio de «encuentro cerrado»: se usa el que `clinical_trace_store._finalized` ya usa,
    y se comprueba llamándolo en vez de confiar en un comentario."""
    import clinical_trace_store as cts
    assert cts._finalized(REFLEXIONADO) is True
    assert cts._finalized(CERRADO) is False
    assert cts._finalized(ABIERTO) is False
    assert (mo.moment_of(REFLEXIONADO) == mo.AFTER_THE_REFLECTION) == cts._finalized(REFLEXIONADO)
    assert (mo.moment_of(CERRADO) == mo.AFTER_THE_REFLECTION) == cts._finalized(CERRADO)


def test_e7_la_lectura_curricular_va_despues_de_la_comparacion():
    """Condición de orden, no de estado: va declarada y se comprueba."""
    assert mo.order_problems(mo.reading_order()) == []
    orden = list(mo.reading_order())
    assert orden.index(mo.THE_CURRICULAR_READING) > orden.index(mo.THE_COMPARISON)


def test_e8_control_un_orden_que_la_pusiera_antes_se_detecta():
    invertido = [mo.THE_RECORD, mo.THE_CURRICULAR_READING, mo.THE_COMPARISON]
    problemas = [item["problem"] for item in mo.order_problems(invertido)]
    assert mo.order_problems(invertido), "el control no detecta nada"
    assert "THE_CURRICULAR_READING_DOES_NOT_COME_AFTER_THE_COMPARISON" in problemas
    assert [item["problem"] for item in mo.order_problems([mo.THE_RECORD])] == ["MISSING_PIECE", "MISSING_PIECE"]


def test_e9_el_momento_no_concede_nada_y_la_aprobacion_no_decide_el_momento():
    """Las dos capas contestan a dos preguntas distintas y ninguna suple a la otra.

    Se mide sobre el código, no sobre la prosa: `moment` no importa el registro —de modo que no puede consultar
    ninguna aprobación— y la concesión no mira el estado de ningún intento.
    """
    import ast
    import inspect
    arbol = ast.parse(inspect.getsource(mo))
    importados = {alias.name for nodo in ast.walk(arbol) if isinstance(nodo, ast.Import)
                  for alias in nodo.names}
    importados |= {nodo.module for nodo in ast.walk(arbol) if isinstance(nodo, ast.ImportFrom) and nodo.module}
    assert "curricular_registry" not in importados and "curricular_program" not in importados, importados
    llamadas = {nodo.func.attr for nodo in ast.walk(arbol)
                if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute)}
    assert "approval_of" not in llamadas and "may_be_read_formatively" not in llamadas, llamadas
    assert "status" not in inspect.getsource(fg.granted_program)


def test_e10_una_lectura_nunca_escribe():
    import copy
    intento = copy.deepcopy(REFLEXIONADO)
    antes = copy.deepcopy(intento)
    mo.reading(intento, approved=True)
    mo.may_show_now(intento, approved=True)
    mo.moment_of(intento)
    assert intento == antes


# -- F. la contradicción con la escalera, medida y no resuelta ---------------------------------------------------
def test_f1_la_escalera_sigue_diciendo_que_no_y_eso_queda_medido():
    """La etapa 4 corresponde a este nivel y la escalera no admite saltos: con S1 a S3 sin conceder, las dos
    fuentes dan respuestas distintas. Se mide y no se elige, como manda `CLAUDE.md`."""
    import test_curriculum_stage_ladder_analysis as sl
    medido = fg.measured_against_the_ladder()
    assert medido["which_stage_this_would_be"] == sl.FORMATIVE_USE
    assert sl.REGISTRY_CORRESPONDENCE[sl.FORMATIVE_USE] == cr.APPROVED_FOR_FORMATIVE_READING
    escalera = sl.ladder_of(cr.emergency_medicine()) if hasattr(sl, "ladder_of") else None
    if escalera is not None:
        assert sl.may_read_formatively(escalera) is False
    assert medido["the_registry_says"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert medido["the_ladder_says"] == sl.NOT_GRANTED


def test_f2_la_contradiccion_no_se_resuelve_aqui():
    medido = fg.measured_against_the_ladder()
    assert "no se decide" in medido["what_is_not_decided_here"] or \
        "no está decidido" in medido["what_is_not_decided_here"] or \
        "elegir en silencio" in medido["what_is_not_decided_here"]
    assert "S6" in medido["what_does_not_change_either_way"]


def test_f3_la_sexta_etapa_sigue_cerrada_pase_lo_que_pase_con_la_cuarta():
    """Lo único que las dos lecturas comparten: ninguna abre la evaluación de competencia."""
    assert cr.may_assess_competence(fg.granted_program()) is False
    assert cr.may_assess_competence(cr.emergency_medicine()) is False


def test_f4_la_lectura_entera_se_puede_leer_de_una_vez():
    lectura = fg.reading()
    assert lectura["approval_today"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert lectura["may_be_read_formatively"] is True
    assert lectura["may_assess_competence"] is False
    assert lectura["may_be_used_with_residents"] is False
    assert "provisionales" in lectura["what_this_is_not"]
