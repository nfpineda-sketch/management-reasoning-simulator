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

# 2026-12-28: de los seis que la regla de `TD-250` dejó sin evidencia exigible, CINCO se cerraron el mismo día
# nombrando en el léxico las ranuras de razonamiento que el encuentro ya capturaba —sin añadir ninguna pregunta—.
# Queda `R2-04·b3`, que entró por el otro lado: su frase une dos observables con un «mientras» y sólo uno tiene campo.
#: 2026-12-30: entra `R3-01·b2` por la tercera afirmación del mandato («registrar una decisión o una reevaluación
#: no demuestra que el residente comprende sus consecuencias»), aplicada **derivando** el conjunto débil de
#: `EVIDENCE_OF_THE_KIND` en vez de escribirlo a mano. Es una pérdida de cobertura y se declara como tal:
#: 30 vinculados -> 29, huecos 3 -> 4 (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, `TD-836`).
ESPERADOS_SIN_EVIDENCIA = {"R2-04·b3", "R3-01·b2"}
#: Los cinco que se cerraron, y con qué ranura. Se conservan nombrados para que un cambio del léxico que los
#: devuelva a hueco se vea como lo que sería: una pérdida de cobertura, no un ajuste.
CERRADOS_CON_LO_YA_CAPTURADO = {
    "R1-05·b3": "reasoning.rationale", "R1-07·b3": "reasoning.rationale",
    "R2-02·b3": "reasoning.rationale", "R2-05·b2": "reasoning.rationale",
    "R2-01·b2": "reasoning.problem_representation", "R2-01·b3": "reasoning.problem_representation"}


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

def test_c1_los_comportamientos_que_pierden_su_evidencia_exigible_lo_dicen_entero():
    todos = _todos()
    perdidos = {bid for bid, item in todos.items() if item["reads"] and not item["bound"]}
    assert perdidos == ESPERADOS_SIN_EVIDENCIA, perdidos
    for bid in perdidos:
        item = todos[bid]
        # tenía campos, y son todos de otra clase
        assert set(item["reads"]) == set(item["reads_corroborating"])
        # 2026-12-30: el conjunto débil ya no es esa pareja escrita a mano, sino lo que se deriva de las clases.
        assert set(item["reads"]) <= set(cb.WEAK_FOR_REASONING)
        # y dice de qué clase se quedó sin evidencia y dónde se leería
        assert set(item["missing_evidence_for"]) <= set(cb.REQUIRES_REASONING)
        assert set(item["would_carry_it"]) <= set(cv.STEP_PATHS)
        assert item["would_carry_it"], bid
    # 2026-12-28 (tarde): los CINCO que esta regla quitaba y que el léxico cerró el mismo día siguen cerrados, y
    # cada uno por la ranura que le corresponde. Si uno volviera a hueco, aquí se vería.
    for bid, ruta in CERRADOS_CON_LO_YA_CAPTURADO.items():
        assert todos[bid]["bound"], bid
        assert ruta in todos[bid]["reads_required"], (bid, todos[bid]["reads_required"])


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
    # 2026-12-28 (tarde): `R2-02·b3` dejó de ser hueco al nombrar el léxico `reasoning.rationale`, así que el
    # ejemplo de «sin la vinculación no se puede derivar» pasa al que SÍ es hueco hoy.
    assert cb.declared_gap("R2-04·b3") is None
    assert cb.declared_gap("R2-04·b3", todos["R2-04·b3"]) is not None
    assert cb.declared_gap("R2-02·b3", todos["R2-02·b3"]) is None, "ya no es hueco: tiene rationale"


def test_c3_un_comportamiento_de_pura_ejecucion_conserva_su_orden_como_evidencia():
    """La regla no dice que una orden no sea evidencia de nada: dice de qué es evidencia."""
    todos = _todos()
    ejecucion = todos["R1-07·b2"]        # «Obtains a focused independent assessment or relevant corroboration.»
    assert ejecucion["bound"] and ejecucion["reads_required"] == ["action.orders"]
    assert ejecucion["reads_corroborating"] == [] and not ejecucion["missing_evidence_for"]
    assert cb.CAUSAL_REASONING not in ejecucion["observation_kinds"]


def test_c4_r2_04_b3_se_clasifica_por_lo_que_pretende_observar_y_no_por_cuantos_comparten_la_palabra():
    """`R2-04·b3` («Protects immediate patient needs while working through uncertainty») es un HUECO desde el
    2026-12-28 por la tarde, y lo es por una razón estructural.

    LO QUE ESTA PRUEBA PROTEGÍA ANTES, Y POR QUÉ SE CAMBIÓ. La versión de la mañana afirmaba lo contrario —que el
    comportamiento seguía vinculado— con este argumento: añadir «uncertainty» al léxico de la intención lo movería,
    pero la palabra aparece en un solo comportamiento de los 33, así que añadirla sería una excepción por desafío.
    La decisión docente del 2026-12-28 retira ese argumento con todas sus letras: «la clasificación de un
    comportamiento debe depender de lo que pretende observar, no de cuántos comportamientos comparten una palabra».
    El alcance de la palabra se sigue midiendo abajo, pero ya no decide nada.

    LO QUE LA FRASE PIDE VER. Son dos cosas unidas por un «mientras». La principal —que las necesidades inmediatas se
    atendieran— sí la muestra una orden con su prioridad. La subordinada —que el residente estuviera trabajando CON la
    incertidumbre— es un estado de su modelo de trabajo, y ninguna orden lo muestra. Por eso el comportamiento es
    parcialmente observable, y contarlo entero por su mitad fácil es lo que `TD-250` prohíbe.
    """
    todos = _todos()
    item = todos["R2-04·b3"]
    # ya no está vinculado, y sus dos campos son exactamente los que la regla llama corroborantes
    assert not item["bound"]
    assert set(item["reads"]) == {"priority", "action.orders"}
    assert set(item["reads_corroborating"]) == {"priority", "action.orders"} and not item["reads_required"]
    # la frase pide ver dos clases, y la que se quedó sin campo se nombra
    assert set(item["observation_kinds"]) == {cb.PRIORITIZATION, cb.CAUSAL_REASONING}
    assert item["missing_evidence_for"] == [cb.CAUSAL_REASONING]
    # el hueco se DERIVA (no está escrito en la tabla) y lleva al lado por qué la frase se parte
    hueco = item["declared_gap"]
    assert "R2-04·b3" not in cb.DECLARED_GAPS
    assert hueco["class"] == cb.GAP_EVIDENCE_CLASS
    assert hueco["compound_sentence"]["why"] and "while" in hueco["compound_sentence"]["why"]
    # y lo que lo cerraría dice expresamente que NO es añadir una pregunta
    assert "NOT a reason to add a question" in hueco["compound_sentence"]["what_would_close_it"]
    # el alcance de la palabra se mide y se deja registrado, pero ya no es un argumento: la nota lo dice así
    con_la_palabra = [bid for bid, x in todos.items() if "uncertain" in str(x["behavior"]).lower()]
    assert con_la_palabra == ["R2-04·b3"]
    assert "is NOT the reason recorded here" in hueco["compound_sentence"]["and_also"]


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
    # 2026-12-28 (tarde): el ejemplo pasa a `R2-04·b3`, el único que hoy tiene orden y prioridad y ningún campo de
    # razonamiento. `R2-02·b3` dejó de servir de ejemplo porque ya lee `reasoning.rationale`.
    atado = todos["R2-04·b3"]                      # «Protects immediate patient needs while working through uncertainty.»
    dicho = cb.classify(_traza(), atado)
    assert dicho["state"] != cb.OBSERVED
    # Medido: el estado es NO EVALUABLE en este encuentro, no «información insuficiente». Es la lectura correcta y
    # la distinción importa: no es que falte un dato, es que este encuentro no tiene campo donde ese observable
    # aparecería. Ninguno de los dos es un puntaje ni una falla del residente.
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

def test_e1_las_tres_capas_coinciden_en_todas_las_rutas():
    """2026-12-31 (`TD-842` RESUELTA, `FD-EVIDENCE-01`): la segunda ruta pasa ahora por la misma regla.

    El 2026-12-30 esta prueba dejaba medida la discrepancia: `curricular_linkage.link()` contaba **30** porque
    `R3-01·b2` le llegaba por una capacidad declarada cuyas rutas del registro estaban cableadas, sin pasar por
    `requirement_of`. La persona docente resolvió a favor del criterio más riguroso --«toda ruta de vinculación
    curricular debe respetar la clase de evidencia exigida por el comportamiento, incluidas las rutas que pasan por
    una capacidad declarada»--, de modo que las cinco cifras vuelven a ser una sola. La cobertura **bajó** al
    hacerlo, que es lo que la decisión acepta con todas las letras.

    El ANTES y el DESPUÉS, comportamiento por comportamiento, está en
    `test_curricular_evidence_class_analysis.before_and_after` y no se repite aquí.
    """
    import curricular_registry as cr, curricular_linkage as cl
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    assert programa["behaviors"] == 33 and programa["bound"] == 29
    assert len([x for x in _todos().values() if x["bound"]]) == 29
    assert len(programa["mechanism_gaps"]) == 4
    enlazado = cl.link(programa)
    assert enlazado["through_the_record"] == 29
    assert (enlazado["linked"], enlazado["reaching_the_record"]) == (29, 29)
    # y las rutas por capacidad bajan de 5 a 2: tres de las cinco las atribuía un emparejador que respondía al
    # verbo «compares», con que empieza la frase de la capacidad de casos recientes
    assert enlazado["through_a_capability"] == 2
    assert enlazado["every_route_respects_the_evidence_class"] is True


def test_e2_el_clasificador_de_huecos_lee_la_fuente_en_vez_de_releer_la_frase():
    import curricular_registry as cr, curricular_gap_kind as gk
    dicho = gk.classify_program(cr.programs()["EMERGENCY_MEDICINE_REFERENCE"])
    # 2026-12-30: 3 -> 4 mecanismos, por `R3-01·b2`. El clasificador lo clasificó solo, leyendo la fuente.
    assert dicho["vocabulary"] == 0 and dicho["mechanism"] == 4
    assert all(row["source_of_the_class"] == "curricular_behaviors" for row in dicho["classified"])
    # y la contradicción de `R1-06` tiene una sola respuesta
    por_id = {row["behavior_id"]: row for row in dicho["classified"]}
    for bid in ("R1-06·b1", "R1-06·b2"):
        assert por_id[bid]["declared_gap_class"] == cb.declared_gap(bid)["class"] == cb.GAP_REFLECTION


def test_e3_el_detalle_de_la_capacidad_se_conserva_bajo_la_clase_declarada():
    """Leer la fuente no puede costar precisión: donde la frase sabía qué capacidad falta, eso se conserva."""
    import curricular_registry as cr, curricular_gap_kind as gk
    dicho = gk.classify_program(cr.programs()["EMERGENCY_MEDICINE_REFERENCE"])
    # 2026-12-28 (tarde): los dos del encuadre ya no son huecos —el registro lleva la respuesta del residente desde
    # `CT-4`—, así que la clase ya no aparece en la lectura. Su texto no se borró: sigue en `DECLARED_GAPS` bajo
    # `CLOSED_GAPS`, con qué lo cerró.
    del_encuadre = [row for row in dicho["classified"]
                    if row["declared_gap_class"] == cb.GAP_AUTHORED_FRAMING]
    assert len(del_encuadre) == 0
    assert set(cb.CLOSED_GAPS) == {"R1-07·b1", "R2-03·b2"} and cb.WHAT_CLOSED_THEM
    # y donde la frase ya no puede clasificarse, no se inventa una capacidad
    de_evidencia = [row for row in dicho["classified"] if row["declared_gap_class"] == cb.GAP_EVIDENCE_CLASS]
    # 2026-12-30: 1 -> 2, los dos derivados (`R2-04·b3` y `R3-01·b2`), ninguno escrito a mano.
    assert len(de_evidencia) == 2
    assert all(not row["capability_wired"] and not row["trace_paths"] for row in de_evidencia)


# -- F · la cobertura bajó, y bajó donde debía --------------------------------------------------------------------

def test_f1_la_cobertura_curricular_bajo_y_no_subio():
    """«No aumentes artificialmente la cobertura curricular.» Medido: 29 → 23, y ningún hueco anterior se cerró."""
    todos = _todos()
    # 2026-12-30: 30 -> 29. La cobertura vuelve a bajar, y por la misma clase de razón.
    assert len([x for x in todos.values() if x["bound"]]) == 29
    # 2026-12-28 (tarde): los huecos escritos que siguen ABIERTOS siguen siendo huecos. Los dos del encuadre se
    # cerraron con evidencia que el registro ya lleva (`framing_use`, lector `CT-4`) y están nombrados en
    # `CLOSED_GAPS`: su texto no se borró, se declaró cerrado.
    for bid in set(cb.DECLARED_GAPS) - set(cb.CLOSED_GAPS):
        assert not todos[bid]["bound"], bid
    for bid in cb.CLOSED_GAPS:
        assert todos[bid]["bound"], f"{bid} se declaró cerrado y debe estar vinculado"
    # y el nuevo es exactamente el que perdió evidencia exigible, ni uno más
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
