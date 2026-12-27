"""El taller de casos: que los cuatro verbos hagan algo, que los huecos se declaren y que ningún estado autorice.

Cada verbo con su control: generar deja huecos **sin rellenar**; revisar distingue un hueco de un valor heredado;
modificar **falla cerrado** ante una ruta que el caso no tiene; y probar dice que no se ancla cuando una modificación
vacía un valor que la regla lee. Ninguna prueba escribe narrativa, ninguna llama a un modelo y ninguna aprueba nada.
"""
from __future__ import annotations

import pytest

import case_workshop as cw
import curricular_program as cp
import curricular_registry as cr

FAMILIA = "gi_bleed"


@pytest.fixture(scope="session", autouse=True)
def fisiologia_de_desarrollo():
    """El lector de fisiología que el taller NO tiene en la aplicación (`TD-493`).

    `case_workshop` dejó de importar `phase5_families` porque, a través de su pantalla, la aplicación alcanzaba
    `clinical_core` fuera de sus dos cruces declarados y un paquete de sólo desarrollo quedaba cableado a
    producción. Un arnés **sí** puede dárselo, y eso es lo que hace este accesorio: todo lo que `TD-491` midió
    sigue medido, y la aplicación sigue sin el camino. `test_e4` comprueba el estado sin lector.
    """
    import case_workshop as taller
    from phase5_families import workshop_reader
    taller.use_physiology(workshop_reader.reader())
    yield
    taller.use_physiology(None)

COMPETENCIA = "R1-05"


@pytest.fixture(scope="module")
def propuesta():
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    return cp.propose(programa, COMPETENCIA, training_level=2, family=FAMILIA)


@pytest.fixture(scope="module")
def generado(propuesta):
    return cw.generate(propuesta, case_id="gi_bleed_workshop_01", family=FAMILIA)


# -- generar ---------------------------------------------------------------------------------------------------

def test_a1_el_esqueleto_sale_de_la_propuesta_y_de_una_plantilla_declarada(generado, propuesta):
    assert generado["state"] == "GENERATED"
    assert generado["case"]["id"] == "gi_bleed_workshop_01"
    assert generado["template"]["case_id"].startswith(FAMILIA)
    assert "declarado y no elegido" in generado["template"]["why"]
    assert generado["from_the_proposal"]["competency"] == propuesta.get("competency")


def test_a2_la_narrativa_queda_como_hueco_y_no_se_rellena(generado):
    """Lo que un modelo escribiría no se escribe: se declara, campo por campo.

    2026-12-24 (`TD-491`), adaptada: `investigations` **sí** aparece en el caso, porque ahí viven seis de los quince
    valores autorizados que la regla certificada del arribo lee y sin ellos el esqueleto no se ancla. Lo que esta
    prueba protegía --que el taller no escriba narrativa-- sigue protegido, y ahora de forma **más** estrecha: los tres
    bloques que son prosa entera siguen ausentes, y del bloque mixto se fija, clave por clave, que no hay nada más que
    los valores autorizados y la duración del estudio que los trae.
    """
    assert sorted(generado["narrative_gaps"]) == sorted(cw.NARRATIVE_FIELDS)
    for campo in cw.NARRATIVE_FIELDS:
        assert "no lo escribe" in generado["narrative_gaps"][campo] or campo == cw.MIXED_FIELD
        if campo != cw.MIXED_FIELD:
            assert campo not in generado["case"], campo
    rutas = cw.authored_paths_in_the_narrative_blocks()
    assert rutas and {ruta[0] for ruta in rutas.values()} == {cw.MIXED_FIELD}, rutas
    permitidos = {}
    for ruta in rutas.values():
        permitidos.setdefault(ruta[1], set()).add(ruta[-1])
    bloque = generado["case"][cw.MIXED_FIELD]
    assert set(bloque) == set(permitidos), "ningún estudio de más, ninguno de menos"
    for estudio, hojas in permitidos.items():
        assert set(bloque[estudio]) <= {"result", "duration_min"}, bloque[estudio]
        assert set(bloque[estudio]["result"]) == hojas, (estudio, bloque[estudio]["result"])


def test_a3_lo_heredado_va_marcado_como_heredado(generado):
    assert set(generado["inherited_from_the_template"]) == set(cw.DECLARATIVE_FIELDS) - {"id"}
    # Y de verdad viene de la plantilla: el bloque del motor nombra la misma familia.
    assert generado["case"]["engine"]["family"] == FAMILIA


# -- revisar ---------------------------------------------------------------------------------------------------

def test_b1_la_revision_distingue_un_hueco_de_un_valor_heredado(generado):
    found = cw.review(generado)
    assert found["narrative_gaps_to_write"] == sorted(cw.NARRATIVE_FIELDS)
    assert found["inherited_values_to_confirm"] == generado["inherited_from_the_template"]
    assert found["narrative_gaps_to_write"] != found["inherited_values_to_confirm"]
    assert found["observable_values"], "la revisión tiene que poder mirar los observables"


def test_b2_revisar_no_aprueba_nada(generado):
    found = cw.review(generado)
    assert found["ready_to_probe"] is True
    assert found["ready_for_a_resident"] is False
    assert "no aprueba" in found["what_review_does_not_do"]


# -- modificar -------------------------------------------------------------------------------------------------

def test_c1_modificar_registra_el_valor_anterior(generado):
    antes = generado["case"]["observable"]["hr"]
    found = cw.modify(generado, {"observable.hr": 118})
    assert found["state"] == "MODIFIED"
    assert found["applied_changes"] == {"observable.hr": {"was": antes, "now": 118}}
    # Y no muta el borrador de entrada: el original conserva su valor.
    assert generado["case"]["observable"]["hr"] == antes


def test_c2_una_ruta_que_el_caso_no_tiene_falla_cerrado(generado):
    """Inventar un campo nuevo no es modificar un caso: es escribir otro, y eso no pasa por aquí."""
    for ruta in ("observable.no_existe", "inventado.algo", "engine.tampoco"):
        with pytest.raises(KeyError):
            cw.modify(generado, {ruta: 1})


# -- probar ----------------------------------------------------------------------------------------------------

def test_d1_el_esqueleto_heredado_de_una_plantilla_que_se_ancla_se_ancla(generado):
    found = cw.probe(cw.modify(generado, {"observable.hr": 118}))
    assert found["the_template_anchors"] is True, found["why_the_template_would_not_anchor"]
    assert found["the_skeleton_is_anchorable"] is True
    assert found["declarative_fields_missing"] == []
    assert found["changes_that_touched_a_value_the_rule_reads"] == ["observable.hr"]
    assert found["narrative_still_missing"] == sorted(cw.NARRATIVE_FIELDS)


def test_d2_el_control_negativo_vaciar_un_valor_lo_deja_sin_anclar(generado):
    found = cw.probe(cw.modify(generado, {"observable.hr": None}))
    assert found["changes_that_emptied_a_value"] == ["observable.hr"]
    assert found["the_skeleton_is_anchorable"] is False


def test_d3_probar_no_valida_ni_aprueba(generado):
    found = cw.probe(generado)
    assert "no valida clínicamente" in found["what_probing_does_not_do"]


# -- el circuito entero, y lo que ninguno de sus estados concede --------------------------------------------------

def test_e1_los_cuatro_verbos_seguidos_dejan_sus_cuatro_estados(propuesta):
    found = cw.circuit(propuesta, case_id="gi_bleed_workshop_02", family=FAMILIA,
                       changes={"observable.sbp": 92})
    assert [found[k]["state"] for k in ("generated", "reviewed", "modified", "probed")] == list(cw.STATES)
    assert found["probed"]["the_skeleton_is_anchorable"] is True
    assert found["modified"]["applied_changes"]["observable.sbp"]["now"] == 92


def test_e2_ningun_estado_habilita_el_uso_con_residentes(propuesta):
    found = cw.circuit(propuesta, case_id="gi_bleed_workshop_03", family=FAMILIA)
    for clave in ("generated", "reviewed", "modified", "probed"):
        assert found[clave]["no_state_authorizes"] == cw.NO_STATE_AUTHORIZES
    assert "pasos independientes" in found["and_none_of_them_authorizes"]
    assert found["reviewed"]["ready_for_a_resident"] is False


def test_e3_el_taller_no_llama_a_ningun_modelo_ni_escribe_nada():
    """La frontera: ni modelo ni persistencia, leídas del árbol sintáctico y no del texto."""
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path(cw.__file__).read_text(encoding="utf-8"))
    nombres = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
    nombres |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
    assert "openai" not in nombres and "clinical_core" not in nombres, nombres
    assert not [n for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr in ("write_text", "write_bytes", "dump")]


# -- F. las doce familias, no una ----------------------------------------------------------------------------------
#
# Hasta el 2026-12-23 este archivo probaba el circuito con UNA familia, `gi_bleed`, y de ahí no se podía saber si el
# taller servía para el banco o sólo para ella. Estas pruebas lo miden sobre las doce.
def _todas_las_familias():
    import clinical_cases
    return sorted(clinical_cases.FAMILIES)


@pytest.fixture(scope="module")
def programa_de_urgencia():
    return cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]


def test_f1_el_circuito_entero_corre_en_las_doce_familias(programa_de_urgencia):
    """Correr no es anclar: lo que se mide aquí es que ninguna familia rompe el circuito, y que las cuatro salidas
    aparecen con su estado. Si una familia no se anclara, se dice en `test_e2` y con el motivo de la regla."""
    for familia in _todas_las_familias():
        propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family=familia)
        salida = cw.circuit(propuesta, case_id=f"{familia}_ws_e1", family=familia)
        assert [salida[clave]["state"] for clave in ("generated", "reviewed", "modified", "probed")] == list(cw.STATES)
        assert salida["probed"]["declarative_fields_missing"] == [], familia
        assert salida["probed"]["narrative_still_missing"] == sorted(cw.NARRATIVE_FIELDS), familia
        assert salida["reviewed"]["ready_for_a_resident"] is False, familia
        assert salida["probed"]["no_state_authorizes"] == cw.NO_STATE_AUTHORIZES, familia


def test_f2_de_las_treinta_y_una_variantes_dos_no_anclan_y_la_causa_es_la_misma(programa_de_urgencia):
    """Medido, no supuesto, y leído de la regla certificada del arribo: `bradycardia_avb3_78f` declara bloqueo AV
    completo y `anaphylaxis_63m_betablocked` declara fibrilación auricular, y la regla sólo ancla un arribo sinusal.
    No es un defecto del taller: es el alcance de la regla, y el taller lo nombra con sus palabras."""
    anclan, no_anclan = [], []
    for familia in _todas_las_familias():
        for plantilla in cw.templates_of(familia):
            (anclan if plantilla["anchors"] else no_anclan).append(plantilla)
    assert len(anclan) + len(no_anclan) == 31, len(anclan) + len(no_anclan)
    assert [p["case_id"] for p in no_anclan] == ["anaphylaxis_63m_betablocked", "bradycardia_avb3_78f"]
    for plantilla in no_anclan:
        assert any("only a sinus arrival is anchored" in motivo for motivo in plantilla["why_it_would_not_anchor"])


def test_f3_la_plantilla_por_omision_de_una_familia_puede_no_anclar_y_el_taller_lo_dice(programa_de_urgencia):
    """El defecto que esto encontró: la plantilla por omisión es la primera por id, y en `bradycardia` ésa es
    justamente la que no ancla, así que la familia entera parecía inservible. En `anaphylaxis` no se veía porque la
    primera sí ancla."""
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="bradycardia")
    salida = cw.circuit(propuesta, case_id="bradycardia_ws_e3", family="bradycardia")
    assert salida["generated"]["template"]["case_id"] == "bradycardia_avb3_78f"
    assert salida["probed"]["the_template_anchors"] is False
    assert salida["probed"]["the_skeleton_is_anchorable"] is False
    assert any("Complete AV block" in motivo
               for motivo in salida["probed"]["why_the_template_would_not_anchor"])
    # y la revisión ofrece las alternativas, sin elegir ninguna
    assert salida["reviewed"]["templates_that_anchor"] == ["bradycardia_bb_54f", "bradycardia_ccb_68m",
                                                           "bradycardia_hyperk_63m"]
    assert [p["case_id"] for p in salida["reviewed"]["templates_that_do_not_anchor"]] == ["bradycardia_avb3_78f"]


def test_f4_con_una_plantilla_anclable_pedida_la_misma_familia_si_se_ancla(programa_de_urgencia):
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="bradycardia")
    salida = cw.circuit(propuesta, case_id="bradycardia_ws_e4", family="bradycardia",
                        template_id="bradycardia_bb_54f")
    assert salida["generated"]["template"]["case_id"] == "bradycardia_bb_54f"
    assert salida["generated"]["template"]["it_was_asked_for"] is True
    assert salida["probed"]["the_template_anchors"] is True
    assert salida["probed"]["the_skeleton_is_anchorable"] is True


def test_f5_la_plantilla_por_omision_no_cambio(programa_de_urgencia):
    """La elección por omisión es declarada y sigue siendo la misma: pedir una plantilla es una capacidad nueva, no
    un cambio de la anterior. Si esto cambiara, los esqueletos de antes dejarían de ser reproducibles."""
    for familia in _todas_las_familias():
        propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family=familia)
        generado = cw.generate(propuesta, case_id=f"{familia}_ws_e5", family=familia)
        assert generado["template"]["case_id"] == cw.templates_of(familia)[0]["case_id"], familia
        assert generado["template"]["it_was_asked_for"] is False


def test_f6_una_plantilla_que_la_familia_no_tiene_falla_cerrado(programa_de_urgencia):
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="gi_bleed")
    with pytest.raises(KeyError) as fallo:
        cw.generate(propuesta, case_id="x", family="gi_bleed", template_id="acs_48m_wellens")
    assert "gi_bleed_57m" in str(fallo.value), "y dice cuáles tiene, en vez de caer en otra"


def test_f7_el_inventario_enumera_y_no_recomienda():
    """La IA propone; la persona docente confirma. El inventario no puede traer una elección hecha.

    `TD-501`, **adaptada sin perder lo que protegía**: el inventario ganó tres campos de **procedencia**
    --de dónde salió el veredicto, de qué fecha y de qué registro--, que es información sobre la lectura, no una
    recomendación. Lo que esta prueba protege, que no aparezca nada que elija por nadie (un «recomendado», un
    orden sugerido, una marca de preferido), **sigue protegido** y ahora se exige por su nombre.
    """
    procedencia = {"source", "read_on", "record_id"}
    for plantilla in cw.templates_of("bradycardia"):
        assert set(plantilla) == {"case_id", "anchors", "why_it_would_not_anchor"} | procedencia, sorted(plantilla)
        assert plantilla["source"] in ("SEALED_RECORD", "LIVE_READER")
        # Y ninguno de los campos nuevos elige: son la lectura y su fecha, nunca una preferencia.
        for nombre in ("recommended", "preferred", "default", "best", "suggested", "rank", "score"):
            assert nombre not in plantilla


# -- G. el cuarto verbo: probar contra la fisiología, no contra la forma (`TD-491`) --------------------------------
#
# Hasta el 2026-12-24 «probar» medía el anclaje de la PLANTILLA y nunca el del borrador. Seis de los quince valores
# que la regla certificada del arribo lee viven en `investigations`, que el taller trataba como un hueco narrativo
# entero, así que el esqueleto salía sin lactato, hemoglobina, potasio ni gasometría y el verbo decía «anclable»
# igual. Estas pruebas fijan las dos mitades de la reparación: que el esqueleto declare lo que la regla lee, y que
# probar lo **corra**.

@pytest.fixture(scope="module")
def probado(generado):
    return cw.probe(cw.modify(generado, {}))


def test_g1_el_esqueleto_declara_por_si_mismo_los_quince_valores_que_la_regla_lee(generado, probado):
    from phase5_families import arrival
    propio = arrival.truth_of_case(generado["case"])
    assert [nombre for nombre in arrival.AUTHORED_ITEMS if propio[nombre] is None] == []
    assert probado["values_the_skeleton_itself_does_not_state"] == []
    assert probado["the_skeleton_itself_anchors"] is True, probado["why_the_skeleton_itself_would_not_anchor"]
    # Y ninguna magnitud se inventó: cada valor heredado es, exactamente, el de la plantilla declarada.
    plantilla = arrival.bank_case(FAMILIA, generado["template"]["case_id"])
    de_la_plantilla = arrival.truth_of_case(plantilla)
    heredados = cw.authored_paths_in_the_narrative_blocks()
    assert len(generado["inherited_authored_values"]) == len(heredados) == 6, heredados
    for item in heredados:
        assert propio[item] == de_la_plantilla[item], item


def test_g2_el_control_del_defecto_sin_heredar_esos_valores_nada_se_ancla(generado):
    """Lo que el verbo anterior no veía, medido: el criterio viejo decía 11 de 12 y lo cierto era 0 de 12."""
    import copy

    import clinical_cases
    from phase5_families import arrival
    antes = copy.deepcopy(generado)
    antes["case"].pop(cw.MIXED_FIELD)
    found = cw.probe(cw.modify(antes, {}))
    assert found["the_skeleton_itself_anchors"] is False
    assert found["values_the_skeleton_itself_does_not_state"] == [
        "lactate_mmol_l", "hb_g_dl", "potassium_mmol_l", "abg_paco2", "abg_hco3", "abg_fio2_percent"]
    assert found["the_template_anchors"] is True, "la tranquilidad falsa: la plantilla sí anclaba"
    assert found["it_was_run"] is False and found["run"]["rows"] == []
    assert found["the_skeleton_is_anchorable"] is False, "y el veredicto ya no se apoya en la plantilla"
    # Las doce familias, no una: con el bloque fuera, ninguna se ancla.
    anclan = decia_el_criterio_viejo = 0
    for familia in sorted(clinical_cases.FAMILIES):
        esqueleto = cw.generate({"competency": COMPETENCIA}, case_id=f"td491_{familia}", family=familia)
        sin_bloque = copy.deepcopy(esqueleto)
        sin_bloque["case"].pop(cw.MIXED_FIELD, None)
        propio = arrival.truth_of_case(sin_bloque["case"])
        anclan += 1 if arrival.refusals_of_truth(propio) == [] else 0
        decia_el_criterio_viejo += 1 if arrival.refusals(familia, esqueleto["template"]["case_id"]) == [] else 0
    assert (anclan, decia_el_criterio_viejo) == (0, 11)


def test_g3_probar_corre_el_nucleo_y_sin_escritores_nada_se_mueve(probado):
    """Una corrida plana es el resultado correcto: sin escritores de enfermedad, el núcleo no inventa un curso."""
    corrida = probado["run"]
    assert probado["it_was_run"] is True and corrida["it_ran"] is True
    assert [fila["minute"] for fila in corrida["rows"]] == list(range(corrida["minutes"] + 1))
    assert corrida["nothing_moved_without_writers"] is True
    assert "ningún escritor de enfermedad" in corrida["what_did_not_run"]


def test_g4_el_pulso_es_la_lectura_que_el_nucleo_no_copia_del_caso(probado):
    """La taquicardia la escribe la enfermedad, no el arribo: al arribo el pulso es la frecuencia intrínseca."""
    corrida = probado["run"]
    assert corrida["readings_the_core_does_not_copy_from_the_case"] == ["pulse_rate_bpm"]
    declarada = corrida["the_arrival_the_case_declares"]["pulse_rate_bpm"]
    derivada = corrida["the_arrival_the_core_derives"]["pulse_rate_bpm"]
    assert derivada < declarada, (derivada, declarada)
    # Y lo que sí copia, lo copia exacto.
    for lectura in ("sbp", "dbp", "respiratory_rate", "spo2", "crt_s", "lactate"):
        assert float(corrida["the_arrival_the_core_derives"][lectura]) == \
            float(corrida["the_arrival_the_case_declares"][lectura]), lectura


def test_g5_una_modificacion_que_la_regla_no_ancla_no_se_corre_y_dice_por_que(generado):
    found = cw.probe(cw.modify(generado, {"observable.rhythm": "Atrial fibrillation"}))
    assert found["the_skeleton_itself_anchors"] is False
    assert found["it_was_run"] is False
    assert any("only a sinus arrival is anchored" in razon
               for razon in found["why_the_skeleton_itself_would_not_anchor"])
    assert found["run"]["why_it_did_not_run"] == found["why_the_skeleton_itself_would_not_anchor"]


def test_g6_una_modificacion_de_la_presion_cambia_lo_que_el_nucleo_deriva(generado, probado):
    """La medida de que probar dejó de ser una comprobación de forma: la consecuencia se mide."""
    bajada = cw.probe(cw.modify(generado, {"observable.sbp": 80, "observable.dbp": 48}))
    assert bajada["it_was_run"] is True
    antes = probado["run"]["the_arrival_the_core_derives"]["map"]
    despues = bajada["run"]["the_arrival_the_core_derives"]["map"]
    assert despues < antes, (antes, despues)
    assert despues == pytest.approx((80 + 2 * 48) / 3.0, abs=0.01), "la PAM que el núcleo deriva, no una copiada"


def test_g7_once_de_las_doce_familias_anclan_por_si_mismas_y_la_doceava_se_rechaza_por_nombre():
    import clinical_cases
    anclan, rechazadas = [], {}
    for familia in sorted(clinical_cases.FAMILIES):
        found = cw.probe(cw.modify(cw.generate({"competency": COMPETENCIA}, case_id=f"g7_{familia}",
                                               family=familia), {}))
        if found["the_skeleton_itself_anchors"]:
            anclan.append(familia)
        else:
            rechazadas[familia] = found["why_the_skeleton_itself_would_not_anchor"]
    assert len(anclan) == 11, (anclan, rechazadas)
    assert list(rechazadas) == ["bradycardia"], rechazadas
    assert any("only a sinus arrival is anchored" in razon for razon in rechazadas["bradycardia"]), rechazadas


def test_g8_los_minutos_que_se_piden_son_los_que_corren(generado):
    corrida = cw.run_of(cw.modify(generado, {}), minutes=3)
    assert corrida["minutes"] == 3
    assert [fila["minute"] for fila in corrida["rows"]] == [0, 1, 2, 3]


# -- H. la extracción del arribo que esto necesitó, con su control de identidad -------------------------------------
#
# `arrival.truth`, `refusals` y `anchors` consultaban el banco; probar un borrador exige las mismas reglas sobre un
# caso que todavía no está en él. La extracción es aditiva y estas pruebas fijan que no cambió nada: sobre las
# variantes del banco, la función de siempre y la nueva dan lo mismo.

def test_h1_sobre_el_banco_la_funcion_de_siempre_y_la_nueva_dan_lo_mismo():
    import clinical_cases
    from phase5_families import arrival
    medidas = 0
    for familia, datos in sorted(clinical_cases.FAMILIES.items()):
        for variante in datos["variants"]:
            caso = str(variante["id"])
            propio = arrival.truth_of_case(arrival.bank_case(familia, caso))
            assert propio == arrival.truth(familia, caso), (familia, caso)
            assert arrival.refusals_of_truth(propio) == arrival.refusals(familia, caso), (familia, caso)
            medidas += 1
    assert medidas == 31, medidas


def test_h2_y_las_anclas_tambien_son_las_mismas():
    from phase5_families import arrival
    for familia, caso in (("gi_bleed", "gi_bleed_57m"), ("hypoglycemia", "hypoglycemia_28m"),
                          ("pneumonia", "pneumonia_46f")):
        propio = arrival.truth_of_case(arrival.bank_case(familia, caso))
        assert arrival.anchors_of_truth(caso, propio) == arrival.anchors(familia, caso), (familia, caso)


# -- I. sin el lector de fisiología, que es como corre la aplicación (`TD-493`) --------------------------------------

def test_i1_sin_lector_el_taller_declara_la_ausencia_y_no_inventa_nada(propuesta):
    """La aplicación importa este taller por su pantalla, así que el taller NO importa `phase5_families`.

    Lo que se comprueba aquí es que, sin el lector, el taller **no** dice que un esqueleto se ancla ni que no se
    ancla: dice que la regla no se leyó. Inventar cualquiera de las dos respuestas sería peor que no tenerla.
    """
    import case_workshop as cw_
    cw_.use_physiology(None)
    try:
        assert cw_.physiology() is None
        assert cw_.authored_paths_in_the_narrative_blocks() == {}
        plantillas = cw_.templates_of(FAMILIA)
        # `TD-501`: sin lector vivo, el inventario trae la **lectura sellada** --lo que la regla certificada dijo
        # el día de su fecha--, y lo dice. No es una lectura viva y no se presenta como tal. Que el taller no
        # INVENTE un veredicto, que es lo que esta prueba protege, se comprueba abajo sobre el esqueleto, donde
        # no hay registro que leer, y en `test_i2` quitando el registro de en medio.
        assert plantillas and all(p["source"] == "SEALED_RECORD" for p in plantillas)
        assert all(p["anchors"] in (True, False) and p["read_on"] for p in plantillas)
        generado = cw_.generate(propuesta, case_id="sin_lector_01", family=FAMILIA)
        # Sin la regla no hay qué heredar, y el esqueleto lo dice en vez de traerse valores a medias.
        assert generado["inherited_authored_values"] == {} and generado["inherited_study_durations"] == {}
        found = cw_.probe(cw_.modify(generado, {}))
        assert found["the_arrival_rule_was_read"] is False
        assert found["the_skeleton_itself_anchors"] is False and found["the_skeleton_is_anchorable"] is False
        assert found["why_the_skeleton_itself_would_not_anchor"] == [cw_.NO_PHYSIOLOGY]
        assert found["it_was_run"] is False and found["run"]["rows"] == []
        assert found["values_the_rule_reads"] == []
    finally:
        from phase5_families import workshop_reader
        cw_.use_physiology(workshop_reader.reader())


def test_i2_sin_lector_y_sin_registro_el_taller_no_dice_ni_que_si_ni_que_no(monkeypatch, tmp_path):
    """`TD-501`: la garantía original de `test_i1`, intacta y en su caso puro.

    Cuando no hay lector vivo **ni** registro sellado que leer, el taller no dice que una plantilla se ancla ni
    que no se ancla: dice que no lo sabe, y por qué. Inventar cualquiera de las dos respuestas sigue siendo peor
    que no tenerla.
    """
    import case_workshop as cw_
    import case_workshop_anchoring as sellado
    cw_.use_physiology(None)
    monkeypatch.setattr(sellado, "RECORD_PATH", tmp_path / "no_esta.json")
    try:
        plantillas = cw_.templates_of(FAMILIA)
        assert plantillas and all(p["anchors"] is None for p in plantillas)
        assert all(sellado.NO_RECORD in p["why_it_would_not_anchor"] for p in plantillas)
        assert all(p["read_on"] is None and p["record_id"] is None for p in plantillas)
    finally:
        from phase5_families import workshop_reader
        cw_.use_physiology(workshop_reader.reader())


def test_i2_el_taller_no_importa_el_paquete_de_solo_desarrollo_ni_el_nucleo():
    """La guarda, leída del árbol sintáctico y no del texto: es lo que `test_shadow_core_isolation` midió roto."""
    import ast
    import pathlib
    for nombre in ("case_workshop.py", "case_workshop_screen.py"):
        arbol = ast.parse(pathlib.Path(nombre).read_text(encoding="utf-8"))
        nombres = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
        nombres |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
        assert "phase5_families" not in nombres and "clinical_core" not in nombres, (nombre, sorted(nombres))
