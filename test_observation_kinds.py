"""LAS SEIS CLASES DE OBSERVACIÓN: una orden no demuestra comprensión (`TD-250`, `TD-531`).

QUÉ DECIDIÓ LA PERSONA DOCENTE (2026-12-28). «Una orden puede constituir evidencia de que una acción fue indicada,
pero no demuestra necesariamente que el residente comprendió su indicación, sus consecuencias o su relación con el
problema clínico.» De ahí seis clases —ejecución de una acción, priorización, razonamiento causal, anticipación de
consecuencias, reevaluación y adaptación— y una regla: para los comportamientos que exigen razonamiento, `priority`
y `action.orders` **no bastan**. Y: «Implementa esta distinción de forma generalizable, evitando excepciones
específicas por desafío.»

QUÉ MIDE ESTE ARNÉS.
  * **A** · las seis clases existen, cada campo del registro sirve a una sola y la adaptación no tiene ninguno;
  * **B** · la clase sale de la frase del comportamiento, por un léxico, y ningún desafío se nombra en ninguna parte;
  * **C** · la regla muerde: seis comportamientos reales pierden su evidencia exigible, y se dice cuál y por qué;
  * **D** · la evidencia corroborante se muestra y **nunca** vuelve observado nada;
  * **E** · una sola fuente de vinculación: las tres capas que releían la frase dan hoy el mismo número (`TD-531`);
  * **F** · la cobertura BAJÓ, y bajó donde debía;
  * **G** · ningún puntaje, ninguna pantalla y ninguna autoridad.

LO QUE NO HACE. No añade ninguna casilla al encuentro, no cambia el léxico de los campos, no toca `clinical_core/`
ni el lector, no aprueba ningún marco y no decide si los seis huecos nuevos se cierran: eso es decisión docente.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_view as cv

ESPERADOS_SIN_EVIDENCIA = {"R1-05·b3", "R1-07·b3", "R2-01·b2", "R2-01·b3", "R2-02·b3", "R2-05·b2"}


def _todos() -> dict:
    import curriculum
    return {item["behavior_id"]: item
            for challenge in curriculum.CHALLENGES for item in cb.bindings_of(challenge)}


# -- A · las seis clases y a qué campo corresponde cada una ------------------------------------------------------

def test_a1_son_seis_clases_distintas_y_cada_una_dice_que_pretende_observar():
    assert len(cb.OBSERVATION_KINDS) == 6 and len(set(cb.OBSERVATION_KINDS)) == 6
    assert set(cb.KIND_MEANING) == set(cb.OBSERVATION_KINDS)
    assert all(cb.KIND_MEANING[k].strip() for k in cb.OBSERVATION_KINDS)
    # y las tres que exigen razonamiento son un subconjunto propio: no todas lo exigen
    assert set(cb.REQUIRES_REASONING) < set(cb.OBSERVATION_KINDS)
    assert cb.EXECUTION not in cb.REQUIRES_REASONING and cb.PRIORITIZATION not in cb.REQUIRES_REASONING


def test_a2_cada_campo_del_registro_sirve_a_una_sola_clase():
    """Ésta es toda la regla, y es la razón por la que no hace falta ninguna excepción por desafío."""
    visto: dict = {}
    for clase, campos in cb.EVIDENCE_OF_THE_KIND.items():
        for campo in campos:
            assert campo not in visto, f"{campo} sirve a {visto.get(campo)} y a {clase}"
            visto[campo] = clase
    assert set(cb.EVIDENCE_OF_THE_KIND) == set(cb.OBSERVATION_KINDS)
    # y todo campo nombrado es un campo de verdad del registro
    assert set(visto) <= cv.STEP_PATHS


def test_a3_la_adaptacion_no_tiene_ningun_campo_y_eso_es_una_medicion_anterior():
    """`TD-280` a `TD-284` establecieron que la adaptación es una relación entre el paso k y el k+1."""
    assert cb.EVIDENCE_OF_THE_KIND[cb.ADAPTATION] == ()
    assert cb.ADAPTATION in cb.REQUIRES_REASONING, "y por eso nunca se da por observada desde un solo paso"
    assert "ENTRE pasos" in cb.KIND_MEANING[cb.ADAPTATION]


# -- B · la clase sale de la frase, y ninguna entrada nombra un desafío ------------------------------------------

def test_b1_la_clase_se_lee_de_la_frase_y_el_lexico_es_publico():
    assert cb.observation_kinds("Orders blood and gives it.") == (cb.EXECUTION,)
    assert cb.CAUSAL_REASONING in cb.observation_kinds("Explains why the pressure fell.")
    assert cb.ANTICIPATION in cb.observation_kinds("States what they expect the response to be.")
    assert cb.REASSESSMENT in cb.observation_kinds("Rechecks the pressure after the bolus.")
    assert cb.ADAPTATION in cb.observation_kinds("Adjusts the plan in light of new information.")
    assert cb.observation_kinds("") == () and cb.observation_kinds(None) == ()


def test_b2_ninguna_entrada_del_lexico_de_la_intencion_nombra_un_desafio():
    """La prohibición de la decisión docente, comprobada sobre el código en vez de prometida en un comentario."""
    import re
    for palabras, _clase in cb.KIND_LEXICON:
        for palabra in palabras:
            assert not re.search(r"\bR[0-9]-[0-9]{2}\b", palabra), palabra
            assert "·b" not in palabra and "challenge" not in palabra.lower()


def test_b3_la_regla_se_aplica_a_los_treinta_y_tres_por_igual():
    todos = _todos()
    assert len(todos) == 33
    # todo comportamiento recibe su clasificación: ninguno queda fuera de la regla
    assert all("observation_kinds" in item for item in todos.values())
    sin_clase = [bid for bid, item in todos.items() if not item["observation_kinds"]]
    assert not sin_clase, f"el léxico de la intención no reconoce: {sin_clase}"
    # y la clasificación NO movió ninguna vinculación salvo las seis que la regla quita: los verbos que se añadieron
    # el 2026-12-28 coinciden con la clase del campo al que cada comportamiento ya estaba ligado
    perdidos = {bid for bid, item in todos.items() if item["reads"] and not item["bound"]}
    assert perdidos == ESPERADOS_SIN_EVIDENCIA, perdidos


# -- C · la regla muerde, y se dice exactamente dónde ------------------------------------------------------------

def test_c1_seis_comportamientos_reales_pierden_su_evidencia_exigible():
    todos = _todos()
    perdidos = {bid for bid, item in todos.items() if item["reads"] and not item["bound"]}
    assert perdidos == ESPERADOS_SIN_EVIDENCIA, perdidos
    for bid in perdidos:
        item = todos[bid]
        # tenía campos, y son todos de otra clase
        assert set(item["reads"]) == set(item["reads_corroborating"])
        assert set(item["reads"]) <= {"priority", "action.orders"}
        # y dice de qué clase se quedó sin evidencia y dónde se leería
        assert set(item["missing_evidence_for"]) <= set(cb.REQUIRES_REASONING)
        assert set(item["would_carry_it"]) <= set(cv.STEP_PATHS)
        assert item["would_carry_it"], bid


def test_c2_el_motivo_del_hueco_se_deriva_y_no_esta_escrito_a_mano():
    """Una tabla escrita no puede cubrir esta clase: no depende del comportamiento sino de la RELACIÓN entre lo que
    pretende observar y los campos que tiene. Por eso se deriva, y por eso no hay excepción por desafío."""
    todos = _todos()
    for bid in ESPERADOS_SIN_EVIDENCIA:
        assert bid not in cb.DECLARED_GAPS, f"{bid} no está escrito en la tabla"
        hueco = todos[bid]["declared_gap"]
        assert hueco is not None and hueco["class"] == cb.GAP_EVIDENCE_CLASS
        assert "no demuestra" in hueco["why"] and "indicó" in hueco["why"]
        assert hueco["source"] and hueco["what_would_close_it"]
        assert hueco["approval"] == cb.PROPOSED
    # y sin la vinculación no se puede derivar: la función lo dice en vez de inventarlo
    assert cb.declared_gap("R2-02·b3") is None
    assert cb.declared_gap("R2-02·b3", todos["R2-02·b3"]) is not None


def test_c3_un_comportamiento_de_pura_ejecucion_conserva_su_orden_como_evidencia():
    """La regla no dice que una orden no sea evidencia de nada: dice de qué es evidencia."""
    todos = _todos()
    ejecucion = todos["R1-07·b2"]        # «Obtains a focused independent assessment or relevant corroboration.»
    assert ejecucion["bound"] and ejecucion["reads_required"] == ["action.orders"]
    assert ejecucion["reads_corroborating"] == [] and not ejecucion["missing_evidence_for"]
    assert cb.CAUSAL_REASONING not in ejecucion["observation_kinds"]


def test_c4_el_caso_que_NO_cayo_en_la_regla_queda_declarado_y_no_resuelto_en_silencio():
    """`R2-04·b3` («Protects immediate patient needs while working through uncertainty») sigue vinculado.

    Lo que esa frase pide observar es que las necesidades inmediatas se protegieran, y eso una orden sí lo muestra;
    «while working through uncertainty» es la circunstancia, no el objeto de la observación. Añadir «uncertainty» al
    léxico de la intención lo habría movido, pero esa palabra aparece en **un solo** comportamiento de los 33: sería
    una excepción por desafío, que es justo lo que la decisión prohíbe. Se mide aquí en vez de resolverse a escondidas.
    """
    todos = _todos()
    item = todos["R2-04·b3"]
    assert item["bound"] and set(item["reads_required"]) == {"priority", "action.orders"}
    assert set(item["observation_kinds"]) <= {cb.EXECUTION, cb.PRIORITIZATION}
    # y la palabra que lo movería alcanza exactamente un comportamiento, que es la medición que lo deja fuera
    con_la_palabra = [bid for bid, x in todos.items() if "uncertain" in str(x["behavior"]).lower()]
    assert con_la_palabra == ["R2-04·b3"]


# -- D · lo corroborante se muestra y nunca vuelve observado nada -------------------------------------------------

def _evento(reasoning: dict | None = None) -> dict:
    """Un evento real del Management Trace, leído por el lector de verdad: nada de pasos inventados a mano."""
    evento = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
              "learner_input": "Give 2 units of blood and recheck the pressure.",
              "interpreted_action": ["blood"], "execution_status": "executed",
              "reasoning": dict(reasoning or {"priority": "control the bleeding"}),
              "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
              "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}},
              "trace_extensions": ["phase0_v1"],
              "orders": [{"order_id": "t0:0", "canonical": "blood 2 units", "class": "blood",
                          "fate": "EXECUTED", "written_at_min": 0, "executed_at_min": 0}],
              "events": [], "limitations": [], "results_pending": [], "time_semantics": [],
              "observation_snapshot": {"minute": 5, "visible": {"sbp": 96}, "static_results_reported": [],
                                       "inconsistencies": []}}
    return evento


def _traza(reasoning: dict | None = None) -> dict:
    import clinical_trace as ct
    return ct.read([_evento(reasoning)])


def test_d1_con_orden_y_prioridad_pero_sin_razonamiento_el_estado_no_es_observado():
    todos = _todos()
    atado = todos["R2-02·b3"]                      # «Relates conflicting evidence to the next management decision.»
    dicho = cb.classify(_traza(), atado)
    assert dicho["state"] != cb.OBSERVED
    assert dicho["state"] == cb.NOT_ASSESSABLE and dicho["gap_class"] == cb.GAP_EVIDENCE_CLASS
    assert "no demuestra" in dicho["why"]


def test_d2_la_misma_lectura_con_razonamiento_expresado_si_es_observada():
    """La regla no cierra la puerta: la pone donde corresponde. Con un comportamiento ligado al razonamiento, lo
    que vuelve observado es el razonamiento, y la orden queda al lado."""
    atado = _todos()["R1-05·b1"]                   # lee `reasoning.problem_representation`
    assert cb.CAUSAL_REASONING in atado["observation_kinds"] and atado["reads_required"]
    dicho = cb.classify(_traza({"problem_representation": "hypovolaemia from an upper GI bleed"}), atado,
                        opportunity={"eligible": True, "state": "YES"})
    assert dicho["state"] == cb.OBSERVED and dicho["evidence"]
    assert all(item["path"].startswith("reasoning.") for item in dicho["evidence"])


def test_d3_lo_corroborante_viaja_en_su_propio_campo_en_los_cinco_desenlaces():
    todos = _todos()
    atado = todos["R2-05·b2"]
    for traza in (_traza(), _traza({"problem_representation": "an upper GI bleed"})):
        dicho = cb.classify(traza, atado)
        assert "evidence" in dicho
        # el campo existe siempre, para que nadie tenga que preguntarse si se perdió algo
        assert "corroborating_evidence" in dicho or dicho["state"] == cb.NOT_ASSESSABLE


# -- E · una sola fuente de vinculación (`TD-531`) ----------------------------------------------------------------

def test_e1_las_tres_capas_que_releian_la_frase_dan_hoy_el_mismo_numero():
    import curricular_registry as cr, curricular_linkage as cl
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    assert programa["behaviors"] == 33 and programa["bound"] == 23
    assert cl.link(programa)["through_the_record"] == 23
    assert len([x for x in _todos().values() if x["bound"]]) == 23
    assert len(programa["mechanism_gaps"]) == 10


def test_e2_el_clasificador_de_huecos_lee_la_fuente_en_vez_de_releer_la_frase():
    import curricular_registry as cr, curricular_gap_kind as gk
    dicho = gk.classify_program(cr.programs()["EMERGENCY_MEDICINE_REFERENCE"])
    assert dicho["vocabulary"] == 0 and dicho["mechanism"] == 10
    assert all(row["source_of_the_class"] == "curricular_behaviors" for row in dicho["classified"])
    # y la contradicción de `R1-06` tiene una sola respuesta
    por_id = {row["behavior_id"]: row for row in dicho["classified"]}
    for bid in ("R1-06·b1", "R1-06·b2"):
        assert por_id[bid]["declared_gap_class"] == cb.declared_gap(bid)["class"] == cb.GAP_REFLECTION


def test_e3_el_detalle_de_la_capacidad_se_conserva_bajo_la_clase_declarada():
    """Leer la fuente no puede costar precisión: donde la frase sabía qué capacidad falta, eso se conserva."""
    import curricular_registry as cr, curricular_gap_kind as gk
    dicho = gk.classify_program(cr.programs()["EMERGENCY_MEDICINE_REFERENCE"])
    del_encuadre = [row for row in dicho["classified"]
                    if row["declared_gap_class"] == cb.GAP_AUTHORED_FRAMING]
    assert len(del_encuadre) == 2
    assert all(row["capability_wired"] and row["trace_paths"] for row in del_encuadre)
    # y donde la frase ya no puede clasificarse, no se inventa una capacidad
    de_evidencia = [row for row in dicho["classified"] if row["declared_gap_class"] == cb.GAP_EVIDENCE_CLASS]
    assert len(de_evidencia) == 6
    assert all(not row["capability_wired"] and not row["trace_paths"] for row in de_evidencia)


# -- F · la cobertura bajó, y bajó donde debía --------------------------------------------------------------------

def test_f1_la_cobertura_curricular_bajo_y_no_subio():
    """«No aumentes artificialmente la cobertura curricular.» Medido: 29 → 23, y ningún hueco anterior se cerró."""
    todos = _todos()
    assert len([x for x in todos.values() if x["bound"]]) == 23
    # los cuatro huecos escritos siguen siendo huecos
    for bid in cb.DECLARED_GAPS:
        assert not todos[bid]["bound"], bid
    # y los seis nuevos son exactamente los que perdieron evidencia exigible, ni uno más
    nuevos = {bid for bid, x in todos.items() if not x["bound"]} - set(cb.DECLARED_GAPS)
    assert nuevos == ESPERADOS_SIN_EVIDENCIA


def test_f2_la_reflexion_de_r1_06_b2_sigue_contada_aparte_y_sin_cambiar_el_estado():
    """`TD-556` no se deshizo al resolver `TD-531`: `R1-06·b2` conserva su evidencia de comprensión expresada."""
    assert "R1-06·b2" in cb.REFLECTION_BINDINGS
    assert cb.REFLECTION_BINDINGS["R1-06·b2"]["changes_the_state"] is False
    assert "R1-06·b1" in cb.NO_REFLECTION_BINDING


# -- G · ningún puntaje, ninguna pantalla, ninguna autoridad -------------------------------------------------------

def test_g1_ninguna_clase_de_observacion_es_un_puntaje_ni_un_orden():
    """Seis nombres, no seis niveles. Nada en esta capa compara dos clases ni las suma."""
    for clase in cb.OBSERVATION_KINDS:
        assert not any(ch.isdigit() for ch in clase), clase
    # el estado sigue siendo uno de los cuatro, y ninguno es un número
    assert len(cb.STATES) == 4 and all(isinstance(s, str) for s in cb.STATES)
    todos = _todos()
    for item in todos.values():
        assert item["approval"] == cb.PROPOSED
        assert isinstance(item["observation_kinds"], list)


def test_g2_ninguna_pantalla_lee_las_clases_de_observacion():
    import ast, pathlib
    arbol = ast.parse(pathlib.Path("app.py").read_text(encoding="utf-8"))
    nombres = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name)}
    assert "observation_kinds" not in nombres and "requirement_of" not in nombres
    # los nombres de la capa no se importan en la aplicación. (`ADAPTATION` a secas aparecería dentro de
    # `ADAPTATION_PLAN_FIELDS`, que es una constante propia de `app.py` y anterior: por eso se comprueba el
    # identificador y el import, no la subcadena.)
    importados = {alias.name for n in ast.walk(arbol) if isinstance(n, ast.Import) for alias in n.names}
    importados |= {n.module for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom) and n.module}
    assert "curricular_gap_kind" not in importados and "curricular_linkage" not in importados
    assert "EVIDENCE_OF_THE_KIND" not in nombres and "WEAK_FOR_REASONING" not in nombres


def test_g3_nada_de_esto_toca_el_nucleo_ni_concede_autoridad():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    import pathlib
    for arch in ("curricular_behaviors.py", "curricular_gap_kind.py", "curricular_program.py",
                 "curricular_linkage.py"):
        texto = pathlib.Path(arch).read_text(encoding="utf-8")
        assert "clinical_core" not in texto, arch


def test_g4_un_comportamiento_ajeno_al_curriculo_no_rompe_la_regla():
    ajeno = {"behavior_id": "X-9·b1", "behavior": "Explains the plan.", "reads": ["priority"],
             "context": [], "bound": False, "observation_kinds": [cb.CAUSAL_REASONING],
             "reads_required": [], "reads_corroborating": ["priority"],
             "missing_evidence_for": [cb.CAUSAL_REASONING],
             "would_carry_it": list(cb.EVIDENCE_OF_THE_KIND[cb.CAUSAL_REASONING])}
    dicho = cb.classify(_traza(), ajeno)
    assert dicho["state"] == cb.NOT_ASSESSABLE and dicho["gap_class"] == cb.GAP_EVIDENCE_CLASS
    with pytest.raises(cb.BehaviorBindingError):
        cb.bindings_of("NOT-A-CHALLENGE")
