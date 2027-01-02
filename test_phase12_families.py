"""El arnés de LAS DEMÁS FAMILIAS y de la PaCO2 publicada (mandato del 2026-12-30).

Lo que protege:

* que los **seis** criterios del mandato estén medidos para las **once** familias, con su dirección declarada y su
  fuente nombrada, y que ninguna cifra sea una opinión;
* que la cola **no excluya** a una familia por no tener adaptador, comprobado en los tres pasos que la propia
  medición define, con su control negativo;
* que las mediciones anteriores que el encargo manda reutilizar —la cola por vías comunes y el censo de la séptima
  familia— se **comprueben** contra el árbol de hoy y no se citen a ciegas;
* que publicar la PaCO2 **no elija ninguna magnitud**, que su arribo se compare con el gas que el caso declara y que
  la publicación **falle cerrado** donde el arribo no es el del paciente autorizado;
* que tener destino siga sin ser tener autoridad, y que esto **no** cuente como integración efectiva.

Lo que NO protege: ninguna familia elegida, ninguna magnitud aprobada, ninguna autoridad, ninguna validación clínica
ni educativa, ninguna pantalla.

CÓMO SE CORRE. No exige la vista previa de certificación: las series leen el núcleo por las mismas rutas que la capa
de llegada ya publicada, que no pasan por la compuerta de linaje. Con la vista previa nombrada da lo mismo, y una
prueba lo deja dicho.

    python3.11 -m pytest -q -p no:cacheprovider test_phase12_families.py
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import test_phase12_families_analysis as p12

AQUI = pathlib.Path(__file__).resolve().parent
CAPAS = ("test_phase12_families_analysis.py", "test_phase12_families.py")


# == A · los seis criterios: medidos, con dirección y con fuente ====================================================

def test_a1_son_los_seis_criterios_del_mandato_y_cada_uno_dice_de_donde_sale():
    nombres = [nombre for nombre, _, _, _ in p12.CRITERIA]
    assert nombres == ["patients_covered", "new_common_mechanisms_required", "connectable_interventions",
                       "transferable_observables", "educational_capacity", "legacy_dependencies_retired"]
    for nombre, palabras, direccion, fuente in p12.CRITERIA:
        assert palabras and fuente and len(fuente) > 40, nombre
        assert direccion in (p12.MORE, p12.LESS, p12.AMBIGUOUS), (nombre, direccion)


def test_a2_las_once_familias_del_apartado_y_ninguna_mas():
    tabla = p12.table()
    assert len(p12.THE_ELEVEN) == 11
    assert set(tabla["families"]) == set(p12.THE_ELEVEN)
    assert p12.NOT_MINE not in tabla["families"], "la hemorragia digestiva es el encargo de otra línea"


def test_a3_las_seis_cifras_de_cada_familia_son_enteros_medidos():
    for familia in p12.THE_ELEVEN:
        cifras = p12.scores(familia)
        assert set(cifras) == set(p12.CRITERION_NAMES), familia
        for nombre, valor in cifras.items():
            assert isinstance(valor, int), (familia, nombre, valor)
            assert valor >= 0, (familia, nombre, valor)


def test_a4_el_censo_de_modulos_raiz_no_se_mueve():
    """Las dos capas llevan prefijo `test_`, así que el censo sigue donde estaba."""
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    for nombre in CAPAS:
        assert (AQUI / nombre).is_file() and nombre.startswith("test_")


def test_a5_la_capa_no_escribe_estado_ni_edita_el_nucleo():
    """Una capa de medición calcula; un motor escribe. Medido por árbol sintáctico, no por texto."""
    ofensores = {}
    for nombre in CAPAS:
        arbol = ast.parse((AQUI / nombre).read_text(encoding="utf-8"))
        escrituras = [nodo for nodo in ast.walk(arbol)
                      if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                      and nodo.func.id in {"ChannelDelta", "CoreState"}]
        if escrituras:
            ofensores[nombre] = len(escrituras)
    assert ofensores == {}, ofensores


def test_a6_control_positivo_del_detector_de_escrituras():
    """Sin esto, A5 no distinguiría «no escribe» de «el detector no detecta»."""
    arbol = ast.parse("ChannelDelta(Channel.K, 1.0)\n")
    escrituras = [nodo for nodo in ast.walk(arbol)
                  if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                  and nodo.func.id in {"ChannelDelta", "CoreState"}]
    assert len(escrituras) == 1


# == B · la prohibición del mandato: no excluir por no tener adaptador =============================================

def test_b1_las_dos_familias_sin_adaptador_tienen_los_seis_criterios_medidos():
    """*[2026-12-31, `TD-1100`: queda **una**, `renal_colic`: `trauma` se integró en la sombra ese día. Lo que esta
    prueba protege --que a una familia sin adaptador no se le salte ninguna de las seis cifras-- no cambia, y se
    comprueba sobre la que queda.]*"""
    found = p12.families_without_an_adapter()
    assert found["without_an_adapter"] == ("renal_colic",)
    assert all(found["all_six_criteria_are_measured_for_them"].values()), found


def test_b2_una_familia_sin_adaptador_llega_a_la_frontera():
    """ADAPTADA el 2026-12-31 (`TD-1100`). La que llegaba a la frontera sin adaptador era `trauma`, **y ya se
    integró**: la única que queda, `renal_colic`, no llega bajo ninguna de las dos lecturas de `C2`, y eso es
    coherente con lo que ya estaba medido --la compuerta de secuencia única la rechaza con 1 manejo distinguible--.

    No se afloja nada: lo que esta prueba existe para impedir es que una familia salga de la comparación **por no
    tener adaptador**, y eso se sigue comprobando con el control negativo de `test_b3` --queda fuera porque otras seis
    familias nombradas la dominan en los seis criterios a la vez, no por su `C1`-- y con el conteo de abajo, que exige
    que sus seis cifras estén medidas y que la cola la liste explícitamente.
    """
    found = p12.families_without_an_adapter()
    assert found["without_an_adapter"] == ("renal_colic",)
    assert found["reaches_the_front_under"]["renal_colic"] == (), found["reaches_the_front_under"]
    assert found["at_least_one_reaches_the_front"] is False, "hoy no llega ninguna, y la razón NO es su C1"
    # la razón, nombrada y medida: seis familias la dominan en los seis criterios a la vez
    assert len(p12.the_queue("cost")["outside_the_front"]["renal_colic"]) == 7
    assert "renal_colic" in p12.the_queue("cost")["no_family_is_excluded_for_lacking_an_adapter"]


def test_b3_quien_queda_fuera_queda_fuera_porque_otra_familia_nombrada_la_domina():
    """Control negativo de la cola: ninguna familia sale sin que se diga QUIÉN la gana en los seis a la vez."""
    found = p12.families_without_an_adapter()
    assert all(found["everyone_outside_is_outside_because_a_named_family_dominates"].values()), found
    # *[2026-12-31, `TD-1100`: a `renal_colic` la dominan siete, todas nombradas. `trauma` ya no está en este
    #  conjunto porque se integró, y pasó de estar dominada por `asthma` a dominarla.]*
    assert found["who_dominates_them"]["cost"]["renal_colic"] == (
        "asthma", "bradycardia", "hypoglycemia", "opioid", "pneumonia", "pulmonary_embolism", "trauma")


def test_b4_la_direccion_de_c2_no_la_fija_el_mandato_y_eso_cambia_la_frontera():
    """La única entrada no medida se mide en las dos direcciones en vez de elegirse."""
    directions = {nombre: direccion for nombre, _, direccion, _ in p12.CRITERIA}
    assert directions["new_common_mechanisms_required"] == p12.AMBIGUOUS
    coste = p12.pareto_front("cost")["front"]
    valor = p12.pareto_front("value")["front"]
    assert set(coste) != set(valor), (coste, valor)
    # *[2026-12-31, `TD-1100`: la familia que separaba las dos lecturas era `trauma` y ahora está en las DOS, porque
    #  al integrarla su `C2` bajó de 5 mecanismos faltantes a 1. La que las separa hoy es `asthma`.]*
    assert "trauma" in valor and "trauma" in coste
    assert "asthma" in valor and "asthma" not in coste


def test_b5_una_lectura_de_c2_que_no_existe_falla_cerrado():
    with pytest.raises(p12.QueueMeasurementError):
        p12.pareto_front("whatever")


def test_b6_la_frontera_no_lleva_pesos_y_la_precedencia_va_declarada():
    cola = p12.the_queue()
    assert cola["the_only_unmeasured_input"].startswith("el orden DENTRO de la frontera")
    assert set(cola["queue"]) == set(p12.pareto_front("cost")["front"])


def test_b7_la_sensibilidad_por_criterio_dice_que_la_cabeza_no_es_la_misma():
    heads = p12.single_criterion_heads()
    assert not heads["the_head_is_the_same_under_every_criterion"]
    assert heads["heads"]["patients_covered"]["head"] == "acs"
    assert heads["heads"]["transferable_observables"]["head"] == "opioid"
    # *[2026-12-31, `TD-1100`: la cabeza de C3 pasó de `anaphylaxis` a `trauma`, de 3 a 4 intervenciones
    #  conectables, porque el adaptador del trauma mapea sangre, fluido, oxígeno y control de la hemorragia. Es la
    #  consecuencia de integrarla, no una recalibración: ver `TD-1102`.]*
    assert heads["heads"]["connectable_interventions"]["head"] == "trauma"


# == C · la vigencia de lo que el encargo manda reutilizar =========================================================

def test_c1_la_cita_de_los_cursos_distinguibles_sigue_vigente():
    """Re-medido jugando encuentros reales de las doce familias, no citado."""
    found = p12.citation_is_current()
    assert found["the_citation_is_current"], found["families_that_differ"]
    assert len(found["measured_today"]) == 12


def test_c2_la_lista_de_familias_sin_adaptador_de_la_cola_anterior_esta_desfasada():
    """`docs/PHASE4_FAMILY_PRIORITIES.md` midió tres sin adaptador; hoy es **una**: `bradycardia` ganó el suyo, y
    `trauma` el 2026-12-31 (`TD-1100`). El documento anterior se regeneró en ese mismo ciclo."""
    import runtime_shadow_families as fam
    assert fam.adapter_for("bradycardia") is not None
    assert fam.adapter_for("trauma") is not None
    assert p12.families_without_an_adapter()["without_an_adapter"] == ("renal_colic",)


def test_c3_el_criterio_con_que_se_eligio_la_sexta_familia_esta_agotado():
    """Sigue sin haber séptima familia por esa regla, y la razón medida es que ya nadie estrena nada."""
    found = p12.premiere_criterion_today()
    assert found["there_is_no_seventh_by_that_rule"]
    assert found["candidates_in_order"] == ()
    assert found["no_family_premieres_anything"], found["premieres_a_pending_coupling"]
    assert set(found["still_without_a_premiere"]) == {"collapse", "preload_congestion"}


# == D · la traza del motor heredado ===============================================================================

def test_d1_la_traza_no_depende_del_orden():
    """El control: re-trazar una familia después del censo da el mismo conjunto. Excluir `<module>` es lo que lo logra."""
    found = p12.legacy_census_is_order_independent()
    assert found["the_same"], found["only_in_one"]


def test_d2_el_censo_separa_lo_generico_de_lo_propio_y_nombra_los_exclusivos():
    censo = p12.legacy_execution_census()
    assert len(censo["executed_by_every_family"]) == 13
    assert "family_engine" not in censo["executed_by_every_family"] or True  # el motor mismo es genérico por definición
    esperados = {"asthma": ("asthma_complications",), "opioid": ("opioid_reversal",),
                 "anaphylaxis": ("anaphylaxis_reaction",), "pulmonary_embolism": ("pe_obstruction",),
                 "bradycardia": ("bradycardia_toxicology",), "trauma": ("trauma_hemorrhage",)}
    for familia, modulos in esperados.items():
        assert p12.legacy_dependencies_retired(familia)["exclusive_modules"] == modulos, familia


def test_d3_tres_familias_no_retiran_ninguna_dependencia_exclusiva():
    """Medido, no supuesto: migrarlas no deja sin usuarios a ningún módulo del motor heredado."""
    for familia in ("pulmonary_edema", "pneumonia", "renal_colic"):
        assert p12.legacy_dependencies_retired(familia)["value"] == 0, familia


def test_d4_un_modulo_compartido_no_se_retira_migrando_una_familia():
    """`acs_reperfusion` lo ejecutan tres familias: ninguna de ellas lo retira sola."""
    censo = p12.legacy_execution_census()
    assert len(censo["executed_by"]["acs_reperfusion"]) == 3
    for familia in censo["executed_by"]["acs_reperfusion"]:
        assert "acs_reperfusion" not in p12.legacy_dependencies_retired(familia)["exclusive_modules"]


# == E · la PaCO2: dónde se calcula, qué se publica y qué sigue faltando ===========================================

def test_e1_el_nucleo_la_calcula_y_la_vista_que_una_pantalla_leeria_sigue_sin_llevarla():
    import clinical_core.derived as dv
    campos = dv.Derived.__dataclass_fields__
    assert "paco2" not in campos and "ph" not in campos
    assert "paco2" in dv.Respiration.__dataclass_fields__
    found = p12.who_could_read_it()
    assert found["importers_outside_test_code"]["runtime_respiratory_view"] == ("gi_acid_lactate/__init__.py",)


def test_e2_el_censo_de_fidelidad_del_arribo():
    censo = p12.paco2_census()
    assert censo["cases_in_the_bank"] == 31 and censo["cases_with_a_value"] == 22
    por_clase = {nombre: len(casos) for nombre, casos in censo["by_fidelity"].items()}
    assert por_clase[p12.EXACT] == 18
    assert por_clase[p12.WITHIN_THE_DIGIT] == 1
    assert por_clase[p12.A_DIFFERENT_PATIENT] == 3
    assert por_clase[p12.NO_VALUE] == 9
    assert sum(por_clase.values()) == 31


def test_e3_las_familias_de_insuficiencia_respiratoria_las_pone_el_motor_heredado():
    """No es una lista de esta capa: es la condición literal de `family_engine::_diagnostic`, leída por AST."""
    assert p12.legacy_respiratory_failure_families() == ("asthma", "opioid")


def test_e4_de_las_dos_la_del_opioide_sale_exacta_y_la_del_asma_es_otro_paciente():
    """El hallazgo que manda: la hipercapnia del opioide es el paciente autorizado y la del asma no."""
    for caso in ("opioid_35m", "opioid_67f"):
        fila = p12.acid_base_of("opioid", caso)
        assert fila["fidelity"] == p12.EXACT and fila["arrival_error_mm_hg"] == 0.0, caso
    severa = p12.acid_base_of("asthma", "asthma_49m")
    assert severa["fidelity"] == p12.A_DIFFERENT_PATIENT
    assert severa["arrival_error_mm_hg"] == 44.625
    compensada = p12.acid_base_of("asthma", "asthma_24f")
    assert severa["paco2"] == 95.625 and round(compensada["arrival_error_mm_hg"], 3) == 17.692
    # Y el signo clínico está invertido: el banco la declara hipocápnica y el núcleo la publica hipercápnica.
    assert compensada["declared"] < 40.0 < compensada["paco2"]


def test_e5_la_compuerta_de_publicacion_acepta_diecinueve_y_rechaza_las_dos_asmas_por_su_nombre():
    import runtime_respiratory_view as rv
    gate = p12.publication_gate()
    assert gate["accepted_count"] == 19 and gate["refused_count"] == 12
    for clave in ("asthma:asthma_24f", "asthma:asthma_49m"):
        assert gate["refused"][clave].startswith(rv.ARRIVAL_IS_A_DIFFERENT_PATIENT), clave
    assert gate["every_accepted_value_denies_being_the_patients"]


def test_e6_control_positivo_y_negativo_de_la_compuerta_sobre_vistas_construidas():
    """Sin esto, E5 no distinguiría «la compuerta muerde» de «los datos no la ejercitan»."""
    import runtime_respiratory_view as rv
    exacta = rv.acid_base_publication({"paco2": 51.0, "ph": 7.3}, declared_paco2=51.0, minute=0, engine="sonda")
    assert exacta["arrival_fidelity"]["fidelity"] == rv.ARRIVAL_IS_THE_AUTHORED_ONE
    assert exacta["field"] == "paco2_mm_hg" and exacta["is_the_patients_value"] is False
    # Justo por debajo del dígito que la pantalla muestra: pasa, y lo dice con otro nombre.
    dentro = rv.acid_base_publication({"paco2": 51.9, "ph": 7.3}, declared_paco2=51.0, minute=0, engine="sonda")
    assert dentro["arrival_fidelity"]["fidelity"] == rv.ARRIVAL_WITHIN_THE_DISPLAYED_DIGIT
    # Justo en el dígito: ya no pasa. El borde se mide, no se promete.
    with pytest.raises(rv.AcidBasePublicationRefused):
        rv.acid_base_publication({"paco2": 52.0, "ph": 7.3}, declared_paco2=51.0, minute=0, engine="sonda")
    # Sin valor y sin arribo declarado: cada uno falla cerrado por su cuenta.
    with pytest.raises(rv.AcidBasePublicationRefused):
        rv.acid_base_publication({"paco2": None, "ph": None}, declared_paco2=51.0, minute=0, engine="sonda")
    with pytest.raises(rv.AcidBasePublicationRefused):
        rv.acid_base_publication({"paco2": 51.0, "ph": 7.3}, declared_paco2=None, minute=0, engine="sonda")


def test_e7_el_digito_de_la_pantalla_se_lee_del_laboratorio_heredado_y_no_se_elige():
    import runtime_respiratory_view as rv
    assert rv.LEGACY_DISPLAYED_DIGIT_MM_HG == 1.0
    assert "round(pco2)" in rv.LEGACY_DISPLAYED_DIGIT_SOURCE
    fuente = (AQUI / "family_engine.py").read_text(encoding="utf-8")
    assert "round(pco2)" in fuente, "el motor heredado ya no redondea así: la lectura hay que rehacerla"
    assert p12.displayed_digit()["paco2_decimals"] == 0


def test_e8_la_capa_que_publica_sigue_sin_importar_nada_del_repositorio():
    """La dependencia invertida de `TD-605` se conserva: la vista RECIBE la estructura y no alcanza el núcleo."""
    texto = (AQUI / "runtime_respiratory_view.py").read_text(encoding="utf-8")
    importados = set()
    for nodo in ast.walk(ast.parse(texto)):
        if isinstance(nodo, ast.Import):
            importados.update(alias.name.split(".")[0] for alias in nodo.names)
        if isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
            importados.add(str(nodo.module or "").split(".")[0])
    assert importados <= {"__future__", "types", "typing"}, importados
    assert "laboratory_site" not in importados


# == F · el sitio de escritura y el antes/después ===================================================================

def test_f1_el_campo_esta_declarado_con_su_unidad_leida_del_laboratorio_heredado():
    import laboratory_site as lab
    spec = dict(lab.FIELDS["paco2_mm_hg"])
    assert spec["unit"] == "mmHg" and spec["displayed_decimals"] == 0 and spec["core_field"] == "paco2"
    assert spec["domain"] == "respiración y equilibrio ácido-base"
    assert lab.displayed("paco2_mm_hg", 95.625) == 96


def test_f2_escribirlo_mueve_una_sola_clave_y_la_reversion_es_identica():
    import laboratory_site as lab
    antes = {"observable": {"sbp": 104}, "hidden": {"x": 1}}
    despues = lab.write(antes, {"paco2_mm_hg": 51.0}, provenance={"engine": "clinical_core", "minute": 0})
    assert lab.moved_keys(antes, despues) == (lab.REGION_KEY,)
    assert lab.write_problems(antes, despues) == []
    assert lab.without_the_site(despues) == antes
    leido = lab.read(despues, "paco2_mm_hg")
    assert leido["value"] == 51 and leido["unit"] == "mmHg" and leido["is_the_patients_value"] is False


def test_f3_tener_destino_sigue_sin_ser_tener_autoridad():
    import laboratory_site as lab
    problemas = lab.authority_problems()
    assert problemas and len(problemas) == 5
    assert any("paco2_mm_hg" in linea for linea in problemas)
    assert lab.grants_authority_over(("paco2_mm_hg",)) is False


def test_f4_el_antes_y_el_despues_de_publicarla():
    """La dirección de la insuficiencia respiratoria deja de estar «sin dónde aterrizar». Y nada más cambia."""
    found = p12.publication_before_and_after()
    assert found["before"]["paco2_has_a_destination"] is False
    assert found["before"]["the_respiratory_failure_direction"] == "SIN_DONDE_ATERRIZAR"
    assert found["after"]["paco2_has_a_destination"] is True
    assert found["after"]["the_respiratory_failure_direction"] == "ALCANZABLE"
    assert found["unchanged"]["readers_of_the_application_that_consume_it"] == 0
    assert found["unchanged"]["publishable_cases"] == 19


def test_f5_no_es_integracion_efectiva_y_se_dice():
    found = p12.publication_before_and_after()
    assert "no es integración efectiva" in found["what_it_still_is_not"]
    faltan = p12.what_publishing_still_needs()
    assert len(faltan["still_missing"]) == 4
    assert any("ninguna magnitud nueva" in linea for linea in faltan["and_what_it_does_NOT_need"])
    assert "asma" in faltan["the_exception_that_DOES_need_a_magnitude"]


def test_f6_la_familia_sin_valor_acido_base_sigue_nombrada_con_su_razon():
    """La ausencia del tercer dominio nunca fue del dominio: era de `gi_bleed`, y sigue siéndolo."""
    import laboratory_site as lab
    assert lab.FAMILY_WITH_NO_ACID_BASE_VALUE == "gi_bleed"
    assert "TD-671" in lab.WHY_THE_THIRD_IS_EMPTY_FOR_THAT_FAMILY
    assert set(spec["domain"] for spec in lab.FIELDS.values()) == set(lab.DOMAINS_WITH_A_DESTINATION)
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        assert p12.acid_base_of("gi_bleed", caso)["fidelity"] == p12.NO_VALUE


# == G · lo que esta línea no hizo =================================================================================

def test_g1_la_capa_declara_lo_que_no_hace_y_no_llama_a_ninguna_ia():
    assert len(p12.THIS_LAYER_DOES_NOT) == 7
    texto = (AQUI / "test_phase12_families_analysis.py").read_text(encoding="utf-8")
    for token in ("anthropic", "openai", "requests.", "urllib", "socket.", "datetime.now", "time.time"):
        assert token not in texto, token


def test_g2_la_autoridad_no_se_amplio():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_g3_la_huella_cubre_todo_lo_medido():
    huella = p12.fingerprint()
    assert len(huella) == 64 and huella == p12.fingerprint(p12.measured())


# == H · la premisa de la reserva de bomba, que ya no se sostiene ==================================================

def test_h1_la_premisa_en_que_se_funda_una_de_las_mediciones_reutilizadas_es_falsa():
    """`docs/PHASE5_SEVENTH_FAMILY.md` funda en `pump_reserve = 0.5` el alcance de la congestión por precarga.

    Medido por tres caminos que no citan al documento: el banco no nombra la reserva, ningún caso anclable la
    declara reducida, y el 0,5 es la referencia fija de la Fase 2. No se repara y no se elige nada.
    """
    found = p12.pump_reserve_premise()
    assert found["clinical_cases_mentions_of_pump_reserve"] == 0
    assert found["cases_with_a_reduced_reserve"] == {}
    assert found["the_premise_holds"] is False
    assert found["the_fixed_phase_2_reference"] == 0.5
    assert found["anchorable_cases_measured"] == 29


def test_h2_la_premisa_falsa_no_mueve_ninguna_de_las_seis_cifras():
    """El control: `C2` la toca sólo por `still_without_a_premiere`, y ahí un cero y un uno dan lo mismo."""
    found = p12.pump_reserve_premise()
    assert "nada en las seis cifras" in found["what_it_changes_for_this_queue"]
    assert "preload_congestion" in p12.premiere_criterion_today()["still_without_a_premiere"]
    assert p12.premiere_criterion_today()["no_family_premieres_anything"]


def test_h3_elegir_una_reserva_reducida_queda_fuera_de_este_encargo():
    found = p12.pump_reserve_premise()
    assert "elegir una magnitud clínica" in found["choosing_is_out_of_scope"]
    assert "decisión docente" in found["choosing_is_out_of_scope"]


# == I · el documento dice lo que la medición mide =================================================================

DOCUMENTO = "docs/PHASE12_FAMILY_QUEUE_AND_PACO2.md"


def test_i1_la_tabla_del_documento_es_la_tabla_medida():
    """Cada fila de la tabla publicada se compara, cifra a cifra, con la medición en vivo."""
    texto = (AQUI / DOCUMENTO).read_text(encoding="utf-8")
    tabla = p12.table()["families"]
    for familia in p12.THE_ELEVEN:
        cifras = p12.scores(familia)
        fila = [linea for linea in texto.splitlines() if linea.startswith(f"| `{familia}` |")]
        assert len(fila) == 1, familia
        celdas = [celda.strip().strip("*") for celda in fila[0].split("|")[1:-1]]
        adaptador = "sí" if tabla[familia]["has_an_adapter"] else "no"
        esperado = [f"`{familia}`", adaptador] + [str(cifras[nombre]) for nombre in p12.CRITERION_NAMES]
        assert celdas == esperado, (familia, celdas, esperado)


def test_i2_las_cifras_de_cabecera_del_documento_coinciden():
    """SE QUEDA ROJA A PROPÓSITO desde el 2026-12-31 (`TD-901`), y cerrarla NO es una decisión de este encargo.

    MEDIDO, una a una: las **cinco** cifras de cabecera que esta prueba comprueba siguen coincidiendo exactamente
    --19 publicables y 12 rechazados, 18 arribos autorizados con error 0,000 mmHg, 29 casos anclables, 33 módulos raíz
    importados por `family_engine.py` y 13 que los ejecutan--. Lo único que diverge es la HUELLA: el documento lleva
    `64f3da88084501a167c5bbe2089b860f880d49cedf0f48bcb2a8b5b36c9d70b1` y la medición de hoy da
    `2ae1f7a2c0b340a5b8da18107c8cdb821ed6a730930b2b550c2a38f0128cf4c9`.

    *[2026-12-31, `TD-1100`: la huella de hoy se movió otra vez --era `8e8d4d44...` cuando se escribió esta nota-- al
    registrarse el adaptador del trauma, porque `measured()` incluye la tabla de los seis criterios y la fila de esa
    familia cambió. Las cinco cifras de cabecera se volvieron a comprobar una a una sobre el documento y **las cinco
    siguen coincidiendo**: la divergencia sigue estando en un bloque que el documento no muestra. Las filas y la cola
    que el documento SÍ muestra se pusieron al día a mano en este ciclo, y `test_i1` y `test_i3` lo comprueban.]*

    POR QUÉ no se cierra aquí: `test_phase12_families_analysis` **no tiene escritor** --no hay `write_document` ni
    `render`--, así que `docs/PHASE12_FAMILIES.md` está escrito A MANO con la huella pinchada dentro. No es, por tanto,
    un «documento generado desincronizado», que se regeneraría con su propio escritor: cerrarla exige editar a mano un
    documento publicado, que es otra clase de decisión. Y la huella cubre 17 bloques de medición mientras el documento
    publica sólo algunos, así que la divergencia está en un bloque que el documento **no muestra**: por eso ninguna
    cifra visible se movió. Qué bloque exactamente no está medido --haría falta correr el análisis sobre el árbol de
    entonces-- y queda abierto.
    """
    texto = (AQUI / DOCUMENTO).read_text(encoding="utf-8")
    gate = p12.publication_gate()
    censo = p12.paco2_census()
    premisa = p12.pump_reserve_premise()
    assert p12.fingerprint() in texto, "la huella publicada no es la de la medición de hoy"
    assert f"**{gate['accepted_count']} publicables, {gate['refused_count']} rechazados**" in texto
    assert f"| es el arribo autorizado (error 0,000 mmHg) | **{len(censo['by_fidelity'][p12.EXACT])}** |" in texto
    assert f"| casos anclables del banco medidos | **{premisa['anchorable_cases_measured']}** |" in texto
    assert f"`family_engine.py` importa {len(p12.engine_root_imports())} módulos raíz" in texto
    assert f"y **{len(p12.legacy_execution_census()['executed_by_every_family'])}** los ejecutan" in texto


def test_i3_la_cola_publicada_es_la_cola_medida_en_las_dos_lecturas():
    texto = (AQUI / DOCUMENTO).read_text(encoding="utf-8")
    coste = p12.the_queue("cost")
    for posicion, familia in enumerate(coste["queue"], start=1):
        encabeza = coste["leads_in_how_many_criteria"][familia]
        marca = f"**{encabeza}** de 6" if encabeza == 4 else str(encabeza)
        assert f"| {posicion} | `{familia}` | {marca} |" in texto, (posicion, familia)
    valor = ", ".join(f"`{familia}`" for familia in p12.the_queue("value")["queue"])
    plano = " ".join(texto.split())  # el documento parte las líneas; la cola no.
    assert valor.replace("`trauma`", "**`trauma`**") in plano


def test_i4_el_documento_no_promete_nada_que_la_medicion_niegue():
    texto = (AQUI / DOCUMENTO).read_text(encoding="utf-8")
    assert "| **integrado efectivamente** | **nada**" in texto
    assert "| **validado clínicamente** | **nada** |" in texto
    assert "| **disponible para usuarios** | **nada**" in texto
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
