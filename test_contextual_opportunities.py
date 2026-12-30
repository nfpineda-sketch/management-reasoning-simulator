"""Las pruebas de las siete oportunidades educativas contextuales y de la única casilla de captura que la medición
justifica. Cada aserción con su control.

Lo que protegen, en orden de importancia:

* **A** · que las siete sean las siete del mandato, y que **ninguna** sea un guion ni una secuencia de respuestas
  correctas: el límite literal del apartado 8;
* **B** · la medición de qué oportunidad tiene campo en el registro y cuál no, con el porqué de cada hueco;
* **C** · que la casilla nueva **no exista** con la compuerta apagada, y que el encuentro sea entonces el del árbol
  base, carácter a carácter;
* **D** · que cuando existe, falle cerrado en cada dirección, con su razón propia en vez de un «todavía no»;
* **E** · las dos prohibiciones permanentes: la reflexión posterior no atribuye comprensión hacia atrás, y la
  evidencia de ejecución no demuestra razonamiento;
* **F** · `TD-281` medida sobre el árbol: quién lee la marca del bloque y qué hace con ella.
"""
from __future__ import annotations

import copy

import pytest

import curricular_behaviors as cb
import non_intervention_capture as ni
from curricular_chain import contextual_opportunities as co

# Los tres turnos que importan, escritos como el registro los lleva.
SIN_ORDEN = {"orders": [], "decision_time_min": 10, "response_time_min": 20}
CON_ORDEN = {"orders": [{"order_id": "o1", "canonical": "2 units PRBC"}],
             "decision_time_min": 10, "response_time_min": 20}
NO_OP = {"orders": [], "decision_time_min": 10, "response_time_min": 10}
ABIERTA = {ni.GATE_VARIABLE: ni.GATE_ON}


# -- A. las siete, y ninguna es un guion ------------------------------------------------------------------------
def test_a1_son_las_siete_del_mandato_con_su_nombre():
    assert len(co.OPPORTUNITIES) == 7
    nombres = {co.DECLARED[clave]["es"] for clave in co.OPPORTUNITIES}
    assert nombres == {"reconocer estabilidad", "decidir no intervenir", "priorizar", "expresar incertidumbre",
                       "anticipar consecuencias", "reevaluar", "adaptar el manejo"}


def test_a2_ninguna_declara_una_accion_esperada_un_orden_ni_un_puntaje():
    """El límite literal: «No conviertas estas oportunidades en guiones ni secuencias de respuestas correctas»."""
    assert co.script_problems() == []
    for clave in co.OPPORTUNITIES:
        fila = co.DECLARED[clave]
        for prohibida in co.SCRIPT_KEYS:
            assert prohibida not in fila, (clave, prohibida)


def test_a3_control_una_oportunidad_escrita_como_guion_se_detecta():
    """Control de `test_a2`: si el detector no encontrara nada nunca, la lista vacía de las siete no significaría
    nada. Las cuatro señales tienen que aparecer sobre el control positivo."""
    problemas = co.script_problems(co.scripted_control())
    assert problemas, "el control positivo no detecta nada"
    assert {item["problem"] for item in problemas} == {co.A_SCRIPT, co.A_SEQUENCE, co.A_SCORE, co.A_CORRECT_ANSWER}


@pytest.mark.parametrize("clave,valor", [("expected_action", "transfundir"), ("required_sequence", ("a", "b")),
                                         ("score", 1), ("threshold", 0.5), ("model_answer", "x")])
def test_a4_control_cada_senal_se_detecta_por_separado(clave, valor):
    """Una por vez: si una sola clave bastara para disparar todas, el detector no distinguiría nada."""
    fila = {"UNA": {**dict(co.DECLARED[co.PRIORITIZE]), clave: valor}}
    problemas = co.script_problems(fila)
    assert len(problemas) == 1 and problemas[0]["key"] == clave, problemas


def test_a5_varios_manejos_distintos_satisfacen_la_misma_oportunidad():
    """La garantía de fondo contra el guion, y no se rehace: el repositorio ya midió que cuatro manejos distintos
    que las personas docentes propusieron como razonables para la misma llegada dan los mismos comportamientos
    observados por cuatro secuencias de órdenes distintas."""
    import test_curricular_strategy_space_analysis as ss
    medido = ss.equifinality("R2-01")
    assert len(medido["strategies"]) == 4, medido["strategies"]
    assert set(medido["categories_proposed"].values()) == {"REASONABLE"}
    secuencias = {tuple(dato["sequence"]) for dato in medido["order_classes"].values()}
    assert len(secuencias) == 4, secuencias


def test_a6_no_se_inventa_ninguna_clase_de_observacion():
    """Las seis clases del repositorio se leen; no se añade una séptima por la puerta de atrás."""
    usadas = {co.DECLARED[clave]["kind"] for clave in co.OPPORTUNITIES} - {co.NO_KIND}
    assert usadas <= set(cb.OBSERVATION_KINDS), usadas
    for clave in co.OPPORTUNITIES:
        kind = co.DECLARED[clave]["kind"]
        if kind != co.NO_KIND:
            assert tuple(cb.EVIDENCE_OF_THE_KIND[kind]) == co.DECLARED[clave]["evidence_would_be"], clave


# -- B. la medición ----------------------------------------------------------------------------------------------
def test_b1_tres_de_las_siete_tienen_campo_y_cuatro_no():
    medido = co.measured()
    assert medido["declared"] == 7
    assert len(medido["with_a_field"]) == 3
    assert len(medido["without_a_field"]) == 4


def test_b2_adaptar_el_manejo_no_es_un_hueco_sino_una_relacion_entre_pasos():
    """La distinción que el repositorio ya midió: una relación entre pasos no cabe en un campo de uno, y no se le
    inventa casilla."""
    medido = co.measured()
    assert medido["a_relation_between_steps_not_a_field"] == (co.ADAPT_MANAGEMENT,)
    assert co.ADAPT_MANAGEMENT not in co.CAPTURE_VERDICT, "adaptar el manejo no pide casilla"
    assert tuple(cb.EVIDENCE_OF_THE_KIND[cb.ADAPTATION]) == ()


def test_b3_cada_oportunidad_sin_campo_dice_por_que_no_lo_tiene():
    for clave in co.measured()["without_a_field"]:
        razon = co.DECLARED[clave]["why_no_field"]
        assert razon and len(razon) > 60, clave


def test_b4_las_tres_sin_campo_que_no_son_relacion_estan_contestadas_cada_una_en_un_sentido():
    """El criterio del mandato se contesta una por una, y no todas que sí: una justifica casilla y dos quedan
    declaradas como huecos con su razón."""
    medido = co.measured()
    tres = set(medido["without_a_field"]) - set(medido["a_relation_between_steps_not_a_field"])
    assert tres == set(co.CAPTURE_VERDICT), tres
    justificadas = [clave for clave, dato in co.CAPTURE_VERDICT.items()
                    if dato["verdict"] == "A_CAPTURE_FIELD_IS_JUSTIFIED"]
    assert justificadas == [co.DECIDE_NOT_TO_INTERVENE]
    for clave, dato in co.CAPTURE_VERDICT.items():
        if clave not in justificadas:
            assert dato["verdict"] == "DECLARED_AS_A_GAP_WITH_ITS_REASON"
            assert dato["what_would_decide_it"], clave


def test_b5_priorizar_y_reevaluar_descansan_solo_en_evidencia_debil_y_se_dice():
    """La prohibición permanente viaja en la fila: `priority` ya estaba declarado débil para razonamiento.

    2026-12-30: **reevaluar** se le une, y es exactamente lo que dice la tercera afirmación del mandato --«registrar
    una decisión o una reevaluación no demuestra que el residente comprende sus consecuencias»--. Las dos casillas
    de la reevaluación siguen siendo la evidencia de SU clase (`REASSESSMENT`); lo que no son es evidencia de
    razonamiento causal, y esta fila lo dice ahora de las dos oportunidades en vez de una.
    """
    assert co.measured()["field_rests_only_on_weak_evidence"] == (co.PRIORITIZE, co.REASSESS)
    for clave in (co.PRIORITIZE, co.REASSESS):
        assert set(co.DECLARED[clave]["evidence_would_be"]) <= set(cb.WEAK_FOR_REASONING), clave


def test_b6_un_hueco_del_registro_no_es_un_desempeno_insuficiente():
    assert "nunca del residente" in co.measured()["what_this_does_not_say"]


def test_b7_una_lectura_nunca_escribe():
    antes = copy.deepcopy(co.DECLARED)
    co.reading()
    co.measured()
    co.script_problems()
    assert co.DECLARED == antes


# -- C. con la compuerta apagada, la casilla no existe -------------------------------------------------------------
def test_c1_apagada_por_omision():
    assert ni.enabled({}) is False
    assert ni.enabled({ni.GATE_VARIABLE: ""}) is False


@pytest.mark.parametrize("valor", ["off", "true", "1", "ON ", "yes", "On", "sí"])
def test_c2_cualquier_valor_que_no_sea_on_falla_cerrado(valor):
    assert ni.enabled({ni.GATE_VARIABLE: valor}) is (valor.strip().lower() == ni.GATE_ON)


def test_c3_apagada_no_ofrece_nada_y_no_escribe_nada():
    turno = copy.deepcopy(SIN_ORDEN)
    antes = copy.deepcopy(turno)
    assert ni.offered_for(turno, {}) is False
    assert ni.pending_for([turno], {}) is None
    with pytest.raises(ni.CaptureRefused) as exc:
        ni.record(turno, "algo", minute=20, environ={})
    assert str(exc.value) == ni.GATE_CLOSED
    assert turno == antes, "la compuerta cerrada dejó rastro en el evento"


def test_c4_control_abierta_si_ofrece_y_si_escribe():
    """Control de `test_c3`: la diferencia tiene que venir de la compuerta, no de que nunca se ofrezca nada."""
    turno = copy.deepcopy(SIN_ORDEN)
    assert ni.offered_for(turno, ABIERTA) is True
    assert ni.pending_for([turno], ABIERTA) == 0
    escrito = ni.record(turno, "Decidí observar antes de transfundir", minute=20, environ=ABIERTA)
    assert escrito["text"] == "Decidí observar antes de transfundir"
    assert turno[ni.KEY]["version"] == ni.VERSION


def test_c5_la_clave_vive_al_lado_y_no_dentro_de_reasoning():
    """Si entrara en `reasoning`, `clinical_trace.RESIDENT_SLOTS` crecería y el digesto de todos los registros ya
    sellados cambiaría. Se comprueba contra las dos declaraciones, no contra un comentario."""
    import clinical_trace as ct
    import reasoning_provenance as rp
    assert ni.KEY not in rp.SLOTS
    assert ni.KEY not in ct.RESIDENT_SLOTS
    turno = copy.deepcopy(SIN_ORDEN)
    ni.record(turno, "x", minute=20, environ=ABIERTA)
    assert "reasoning" not in turno
    assert ni.KEY in turno


def test_c6_la_casilla_no_mueve_el_censo_de_modulos_raiz():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370


# -- D. falla cerrado en cada dirección, con su razón propia --------------------------------------------------------
def test_d1_un_turno_con_ordenes_no_tiene_no_intervencion_que_registrar():
    assert ni.offered_for(copy.deepcopy(CON_ORDEN), ABIERTA) is False
    assert ni.why_not(copy.deepcopy(CON_ORDEN), "x", 20, ABIERTA) == ni.THERE_WERE_ORDERS


def test_d2_un_turno_que_no_movio_el_reloj_no_es_una_decision_de_no_intervenir():
    """El repositorio ya tiene nombre para eso —el no-op de aclaración, `FD-FINALPILOT-01`— y confundirlos
    registraría como conducta lo que es una pregunta."""
    assert ni.clock_moved(NO_OP) is False
    assert ni.why_not(copy.deepcopy(NO_OP), "x", 20, ABIERTA) == ni.THE_CLOCK_DID_NOT_MOVE


def test_d3_una_casilla_vacia_no_se_guarda():
    for texto in (None, "", "   ", "\n"):
        assert ni.why_not(copy.deepcopy(SIN_ORDEN), texto, 20, ABIERTA) == ni.NOTHING_WRITTEN


def test_d4_la_primera_mano_queda():
    turno = copy.deepcopy(SIN_ORDEN)
    primera = ni.record(turno, "la primera", minute=20, environ=ABIERTA)
    assert ni.why_not(turno, "la segunda", 21, ABIERTA) == ni.ALREADY_WRITTEN
    with pytest.raises(ni.CaptureRefused):
        ni.record(turno, "la segunda", minute=21, environ=ABIERTA)
    assert turno[ni.KEY]["text"] == primera["text"]


def test_d5_sin_minuto_no_se_escribe():
    assert ni.why_not(copy.deepcopy(SIN_ORDEN), "x", None, ABIERTA) == ni.NOT_PLACEABLE


def test_d6_cada_negativa_tiene_su_razon_y_ninguna_es_generica():
    assert set(ni.REFUSALS) == set(ni.REFUSAL_MEANING)
    assert len(set(ni.REFUSAL_MEANING.values())) == len(ni.REFUSALS)
    for razon, texto in ni.REFUSAL_MEANING.items():
        assert len(texto) > 40, razon


def test_d7_se_ofrece_una_sola_a_la_vez():
    """Ofrecer varias convertiría el encuentro en un cuestionario: `pending_for` devuelve una, la más reciente."""
    filas = [copy.deepcopy(SIN_ORDEN), copy.deepcopy(CON_ORDEN), copy.deepcopy(SIN_ORDEN)]
    assert ni.pending_for(filas, ABIERTA) == 2
    ni.record(filas[2], "x", minute=20, environ=ABIERTA)
    assert ni.pending_for(filas, ABIERTA) == 0


def test_d8_en_un_encuentro_de_puras_ordenes_no_se_ofrece_nunca():
    filas = [copy.deepcopy(CON_ORDEN) for _ in range(5)]
    assert ni.pending_for(filas, ABIERTA) is None
    assert ni.reading(filas, ABIERTA)["turns_without_an_order_that_advanced_the_clock"] == ()


# -- E. las dos prohibiciones permanentes ----------------------------------------------------------------------------
def test_e1_la_casilla_es_del_encuentro_y_no_de_la_reflexion_posterior():
    """«No uses la reflexión posterior para atribuir retrospectivamente una comprensión no registrada durante el
    encuentro»: esta casilla se escribe en el turno, con su minuto, bajo la procedencia de lo expresado al decidir."""
    import reasoning_provenance as rp
    assert ni.PROVENANCE == rp.STATED
    assert ni.PROVENANCE != rp.RETROSPECTIVE
    turno = copy.deepcopy(SIN_ORDEN)
    escrito = ni.record(turno, "x", minute=20, environ=ABIERTA)
    assert escrito["written_at_min"] == 20
    assert escrito["decision_time_min"] == 10 and escrito["response_time_min"] == 20
    assert "no son la reflexión posterior" in ni.CAVEAT.lower()
    assert "durante" in ni.CAVEAT.lower()


def test_e2_lo_que_registra_no_es_una_orden_ni_su_ausencia():
    """«La evidencia de ejecución no demuestra por sí sola razonamiento o comprensión»: por eso lo escrito no se
    cuenta como una orden, y tampoco como la ausencia de una."""
    turno = copy.deepcopy(SIN_ORDEN)
    escrito = ni.record(turno, "x", minute=20, environ=ABIERTA)
    assert escrito["is_not"] == "AN_ORDER_AND_NOT_THE_ABSENCE_OF_ONE"
    assert turno["orders"] == [], "la captura tocó el libro de órdenes"


def test_e3_no_clasifica_lo_que_el_residente_escribio():
    """Guarda sus palabras tal como las escribió y no les pone una categoría, un juicio ni una cifra."""
    turno = copy.deepcopy(SIN_ORDEN)
    escrito = ni.record(turno, "  Decidí esperar  ", minute=20, environ=ABIERTA)
    assert escrito["text"] == "Decidí esperar"
    numeros = [clave for clave, valor in escrito.items() if isinstance(valor, (int, float))
               and not isinstance(valor, bool)]
    assert set(numeros) <= {"written_at_min", "decision_time_min", "response_time_min"}, numeros
    assert not any(clave in escrito for clave in ("score", "classification", "judgment", "correct", "quality"))


def test_e4_una_casilla_vacia_no_es_una_omision_demostrada():
    filas = [copy.deepcopy(SIN_ORDEN)]
    lectura = ni.reading(filas, ABIERTA)
    assert lectura["of_those_without_a_capture"] == (0,)
    assert "no es un desempeño insuficiente" in lectura["absence_caveat"]


def test_e5_la_pregunta_no_sugiere_ninguna_conducta_y_la_ayuda_no_nombra_el_paciente():
    for texto in (ni.QUESTION, ni.QUESTION_ES, ni.HELP, ni.HELP_ES):
        bajo = texto.lower()
        for palabra in ("transfus", "fluid", "cristaloide", "vasopres", "norepinef", "sangr", "bleed",
                        "should", "deberías", "correct"):
            assert palabra not in bajo, (texto, palabra)
    assert "no hay una respuesta esperada" in ni.HELP_ES.lower()
    assert "no expected answer" in ni.HELP.lower()


def test_e6_no_importa_ninguna_ia():
    import ast
    import inspect
    arbol = ast.parse(inspect.getsource(ni))
    importados = {alias.name.split(".")[0] for nodo in ast.walk(arbol) if isinstance(nodo, ast.Import)
                  for alias in nodo.names}
    importados |= {str(nodo.module).split(".")[0] for nodo in ast.walk(arbol)
                   if isinstance(nodo, ast.ImportFrom) and nodo.module}
    assert importados == {"os", "typing", "reasoning_provenance", "__future__"}, importados


def test_e7_una_lectura_nunca_escribe():
    filas = [copy.deepcopy(SIN_ORDEN), copy.deepcopy(CON_ORDEN)]
    antes = copy.deepcopy(filas)
    ni.reading(filas, ABIERTA)
    ni.captures(filas)
    ni.offered_for(filas[0], ABIERTA)
    ni.pending_for(filas, ABIERTA)
    assert filas == antes


# -- F. TD-281, medida sobre el árbol ----------------------------------------------------------------------------
def test_f1_la_capa_de_lectura_dice_a_que_pregunta_contesta_cada_respuesta():
    """La mitad de `TD-281` que ya está cerrada, comprobada aquí para que su cambio se vea: la marca del bloque es
    del BLOQUE y la lectura no la toma por evidencia de una comparación retrospectiva."""
    lectura = cb.reflection_of({"payload": {"session": {"precomparison_decision_review": {
        "d1": {"what_changed": "algo", "what_would_you_do_next": "otra cosa"}}}}})
    assert lectura["source"] == cb.AFTER_THE_ENCOUNTER
    assert lectura["answers_by_question"] == {"what_changed": 1, "what_would_you_do_next": 1}
    assert "not of each question" in lectura["the_block_flag_is_not_the_evidence"]


def test_f2_ningun_modulo_de_la_aplicacion_lee_la_marca_del_bloque_como_evidencia():
    """La mitad que quedaba de `TD-281`, medida y no supuesta: se recorre el árbol y se cuenta quién lee la marca
    `decision_review.retrospective` y qué hace con ella. Reescribir los intentos ya guardados está prohibido por el
    propio mandato («no realices rellenos retroactivos masivos»), así que lo que se puede garantizar es que nadie
    la lea como evidencia; eso es lo que se mide."""
    import pathlib
    import re
    raiz = pathlib.Path(__file__).resolve().parent
    patron = re.compile(r"""decision_review[^\n]{0,80}\[["']retrospective["']\]"""
                        r"""|decision_review[^\n]{0,80}get\(["']retrospective["']\)""")
    lectores = {}
    for ruta in sorted(raiz.glob("*.py")) + sorted(raiz.glob("*/*.py")):
        if ruta.name.startswith("test_"):
            continue
        hallados = patron.findall(ruta.read_text(encoding="utf-8"))
        if hallados:
            lectores[ruta.name] = len(hallados)
    assert lectores == {}, lectores


def test_f3_control_el_detector_de_f2_si_encuentra_lo_que_busca(tmp_path):
    """Control de `test_f2`: un módulo que de verdad leyera la marca tiene que aparecer. Sin esto, el cero de
    arriba podría ser un patrón que no encuentra nada."""
    import re
    patron = re.compile(r"""decision_review[^\n]{0,80}\[["']retrospective["']\]"""
                        r"""|decision_review[^\n]{0,80}get\(["']retrospective["']\)""")
    positivo = 'hubo = payload["decision_review"]["retrospective"]\n'
    segundo = 'hubo = dict(payload.get("decision_review") or {}).get("retrospective")\n'
    assert patron.findall(positivo), "el patrón no ve la lectura por índice"
    assert patron.findall(segundo), "el patrón no ve la lectura por get"


def test_f4_la_marca_se_sigue_escribiendo_donde_estaba_y_no_se_toco():
    """Ni un intento reescrito: la marca sigue en `app.py` tal cual, y lo que cambia es que nadie la lee como
    evidencia."""
    import pathlib
    fuente = (pathlib.Path(__file__).resolve().parent / "app.py").read_text(encoding="utf-8")
    assert '"decision_review": {\n            "retrospective": True,' in fuente


# -- G. los siete eslabones, que ya existen y no se rehacen --------------------------------------------------------
def test_g1_son_exactamente_los_siete_eslabones_del_repositorio():
    """La única prueba donde importar el módulo de análisis es legítimo: comprueba que los nombres declarados en la
    capa de producción son los mismos, sin que la aplicación tenga que alcanzarlo (`TD-446`)."""
    import test_reasoning_consolidation_analysis as rc
    assert set(co.LINKS) == set(rc.LINK_TITLES)
    assert len(co.LINKS) == 7
    assert co.LINKS_AS_THE_REPOSITORY_ORDERS_THEM == tuple(rc.LINK_TITLES)


def test_g2_el_orden_del_mandato_y_el_del_repositorio_difieren_y_se_declaran_los_dos():
    """Hallazgo pequeño y material: son los mismos siete y el orden no es el mismo. No se reordena en silencio."""
    assert co.LINKS != co.LINKS_AS_THE_REPOSITORY_ORDERS_THEM
    assert co.LINKS.index(co.REASSESSMENT) == 3
    assert co.LINKS_AS_THE_REPOSITORY_ORDERS_THEM.index(co.REASSESSMENT) == 4
    assert "ninguno se añade ni se quita" in co.ORDER_DIFFERENCE


def test_g3_la_capa_de_produccion_no_importa_ningun_modulo_de_prueba():
    """Lo que `TD-446` cortó: por el paquete curricular la aplicación alcanzaba el núcleo a través de módulos de
    análisis de prueba. Se mide sobre el código, no sobre la intención."""
    import ast
    import inspect
    arbol = ast.parse(inspect.getsource(co))
    importados = {alias.name.split(".")[0] for nodo in ast.walk(arbol) if isinstance(nodo, ast.Import)
                  for alias in nodo.names}
    importados |= {str(nodo.module).split(".")[0] for nodo in ast.walk(arbol)
                   if isinstance(nodo, ast.ImportFrom) and nodo.module}
    assert not any(nombre.startswith("test_") for nombre in importados), importados
    assert "clinical_core" not in importados, importados


def test_g4_cada_oportunidad_mira_un_eslabon_y_dos_eslabones_no_los_mira_ninguna():
    mapa = co.links_of_the_opportunities()
    assert set(mapa["link_of"]) == set(co.OPPORTUNITIES)
    assert set(mapa["link_of"].values()) <= set(co.LINKS)
    sin_oportunidad = {eslabon for eslabon, claves in mapa["opportunities_of_the_link"].items() if not claves}
    assert sin_oportunidad == set(co.LINKS_NO_OPPORTUNITY_LOOKS_AT)
    assert sin_oportunidad == {co.RESPONSE, co.INTERPRETATION}
    for eslabon, razon in co.LINKS_NO_OPPORTUNITY_LOOKS_AT.items():
        assert len(razon) > 60, eslabon


def test_g5_dos_oportunidades_pueden_mirar_el_mismo_eslabon():
    """No es un defecto: priorizar y decidir no intervenir se ven las dos en la decisión, y son dos cosas
    distintas. Es justamente por qué la casilla nueva aporta lo que `priority` no aporta."""
    compartidos = co.links_of_the_opportunities()["links_shared_by_more_than_one"]
    assert compartidos[co.DECISION] == (co.DECIDE_NOT_TO_INTERVENE, co.PRIORITIZE)
    assert co.DECLARED[co.PRIORITIZE]["evidence_would_be"] != \
        co.DECLARED[co.DECIDE_NOT_TO_INTERVENE]["evidence_would_be"]


def test_g6_el_mapa_no_dice_que_un_eslabon_vacio_sea_un_desempeno_insuficiente():
    assert "desempeño insuficiente" in co.links_of_the_opportunities()["what_this_does_not_say"]
