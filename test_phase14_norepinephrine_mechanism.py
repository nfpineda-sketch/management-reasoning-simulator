"""P14-NE: lo que la medición de la sexta intervención dice, comprobado.

La medición vive en `test_phase14_norepinephrine_mechanism_analysis.py`; aquí se comprueba que dice la verdad y que
cada afirmación del documento sale de una lectura y no de un documento.

CÓMO SE LEEN LOS TRES ESTADOS. Este archivo está en la **zona del tono**, donde la compuerta de linaje exige un
núcleo CERTIFICADO y el activo es `CANDIDATE`:

* las pruebas de las puertas 2 y 3 **se SALTAN** sin la vista previa de certificación y dicen por qué (`-rs` las
  muestra). No se ponen rojas: medir con el linaje cerrado es medir otra cosa;
* las pruebas del linaje van marcadas `real_core_lineage`, de modo que **nunca** se previsualizan y pasan en las dos
  direcciones;
* todo lo demás --el lector congelado, la puerta 1, los controles cruzados, las formas de espejo-- pasa en las dos.
"""
from __future__ import annotations

import pytest

import test_phase14_norepinephrine_mechanism_analysis as ne


def _needs_the_preview():
    """Salta cuando la compuerta de linaje detiene al lector del tono, diciendo el motivo que ella misma publica."""
    reason = ne._lineage()
    if reason is not None:
        pytest.skip(f"la compuerta de linaje detiene al lector del tono: {reason}. Medir las puertas 2 y 3 exige la "
                    "vista previa de certificación, y esta prueba NO la fuerza")


# == A · la autocomprobación y lo que esta capa no hace ========================================================
def test_a1_la_medicion_es_coherente_consigo_misma():
    assert ne.problems() == [], ne.problems()


def test_a2_ninguna_cifra_llega_sin_decir_que_mide():
    for name, row in ne.the_counts().items():
        if not isinstance(row, dict):
            continue
        assert row.get("what_it_counts"), name
        assert isinstance(row.get("count"), int) and isinstance(row.get("of"), int), name


def test_a3_lo_que_esta_capa_no_hace_nombra_lo_que_no_toca():
    dicho = " ".join(ne.what_this_does_not_do())
    for palabra in ("ADAPTERS", "COMMON_CORE_RUNTIME_AUTHORITY", "clinical_core/", "concesión", "instantánea"):
        assert palabra in dicho, palabra


# == B · la capa 1: el lector congelado ========================================================================
def test_b1_la_tasa_absoluta_explicita_llega_y_un_objetivo_no():
    """`FD-TARGET-01` y `FD-ORDER-01`, comprobados desde aquí: el lector se consulta y no se toca."""
    por_texto = ne.the_frozen_reader_on_each_text()["per_text"]
    llega = por_texto["Start norepinephrine at 10 mcg/min"]
    assert llega["reaches_the_mirror_as_a_norepinephrine_action"] is True
    assert llega["actions"][0]["operation"] == "start" and llega["actions"][0]["rate"] == 10.0
    assert llega["actions"][0]["units"] == "mcg/min"
    for texto in ("titrate norepinephrine to MAP 65", "increase norepinephrine to 12", "restart norepinephrine"):
        fila = por_texto[texto]
        assert fila["reaches_the_mirror_as_a_norepinephrine_action"] is False, texto
        assert fila["actions"][0]["is_the_approved_incomplete_rate_question"] is True, texto
        assert fila["actions"][0]["rate"] is None and fila["actions"][0]["units"] is None, texto


def test_b2_la_capa_1_existe_aunque_el_nucleo_no_represente_el_farmaco():
    """La orden solicitada es un hecho del lector: no depende de ninguna puerta ni de ninguna autoridad."""
    por_texto = ne.the_frozen_reader_on_each_text()["per_text"]
    assert por_texto["Stop norepinephrine"]["actions"][0]["operation"] == "stop"
    puerta = ne.the_three_doors()["doors"]["1_adaptador_registrado"]
    assert puerta["declares_the_reader"] is None
    assert "norepinephrine" not in puerta["maps"]


# == C · la capa 2: la ejecución logística, por las dos lecturas ===============================================
def test_c1_la_autoridad_lee_las_tres_formas_ratificadas_y_rechaza_lo_demas():
    por_forma = ne.the_authority_order_contract()["per_form"]
    for soportada in ("tasa_absoluta_explicita", "aumento_con_tasa_absoluta", "suspension"):
        assert por_forma[soportada]["the_authority_carries_it"] is True, soportada
        assert por_forma[soportada]["authority_reads"]["problem"] is None, soportada
    assert por_forma["dosis_por_peso"]["authority_reads"]["problem"] == "NE_RATE_IN_UNITS_OTHER_THAN_MCG_MIN"
    assert por_forma["numero_sin_unidades"]["authority_reads"]["problem"] == "NE_RATE_WITHOUT_UNITS"
    assert por_forma["dosis_por_peso"]["authority_reads"]["rate_mcg_min"] is None, "nunca se convierte por peso"


def test_c2_las_dos_lecturas_independientes_difieren_en_una_forma_alcanzable():
    """**Hallazgo material, medido y no afirmado** (`TD-1752`).

    El mapeo del espejo lee CUATRO operaciones, entre ellas una continuación pelada que lleva como la misma tasa; la
    autoridad hace cumplir las cinco formas ratificadas por `FD-NR-01`, todas con tasa absoluta explícita, y la
    rechaza. Las dos son seguras y **no son la misma respuesta**, y la forma es alcanzable desde un texto real.
    """
    lecturas = ne.the_two_readings_of_the_same_sequence()
    assert lecturas["refused"] is None, lecturas["refused"]
    assert lecturas["they_agree"] is False
    assert lecturas["the_mirror"]["per_order"][1]["outcome"] == "IDEMPOTENT_NO_CHANGE"
    assert lecturas["the_mirror"]["per_order"][1]["carried"] is True
    assert lecturas["the_mirror"]["declared_gaps"] == ()
    assert lecturas["the_authority"]["ok"] is False
    assert lecturas["the_authority"]["problems"] == ("NE_CONTINUATION_WITHOUT_AN_EXPLICIT_RATE",)
    assert lecturas["the_authority"]["orders_it_read"] == ("a",)
    # y es alcanzable: el lector congelado SÍ entrega la continuación pelada como acción de norepinefrina
    por_texto = ne.the_frozen_reader_on_each_text()["per_text"]["continue norepinephrine"]
    assert por_texto["reaches_the_mirror_as_a_norepinephrine_action"] is True
    assert por_texto["actions"][0]["operation"] == "continue" and por_texto["actions"][0]["rate"] is None


# == D · la capa 3: las tres puertas ===========================================================================
def test_d1_la_puerta_del_adaptador_registrado_no_construye_ningun_escritor():
    """Pasa en las dos direcciones: la puerta 1 no depende del linaje porque no declara el lector."""
    puerta = ne.the_three_doors()["doors"]["1_adaptador_registrado"]
    for caso, celda in puerta["per_case"].items():
        assert celda["refused"] is None, caso
        assert celda["writers_built"] == 0, caso
        assert celda["quantities_moved"] == {}, caso
        assert celda["tone_gain_declared"] is None, caso
        assert celda["gap_kinds"] == ("norepinephrine",), caso


def test_d2_la_puerta_ligada_a_la_instantanea_ratificada_mueve_nueve_cantidades():
    _needs_the_preview()
    puerta = ne.the_three_doors()["doors"]["3_adaptador_ligado_a_la_instantanea"]
    assert puerta["declares_the_reader"] == ne.WITNESS
    assert "norepinephrine" in puerta["maps"]
    for caso, celda in puerta["per_case"].items():
        assert celda["refused"] is None, caso
        assert celda["writers_built"] == 1 and celda["writer_types"] == ("norepinephrine",), caso
        assert celda["tone_gain_declared"] == 0.6, caso
        movidas = celda["quantities_moved"]
        assert len(movidas) == 9, (caso, sorted(movidas))
        assert movidas["sbp"]["diferencia"] > 10.0, (caso, movidas["sbp"])
        assert movidas["map"]["diferencia"] > 9.0, (caso, movidas["map"])


def test_d3_la_puerta_del_laboratorio_mueve_el_mismo_mecanismo():
    """La copia con testigo y la ligada a la instantánea mueven las MISMAS cantidades: es el mismo mecanismo.

    Los valores absolutos difieren porque la ligada corre además la instantánea de presión de GI, que cambia el
    arribo y la escala. Lo que se exige aquí es la identidad del **conjunto** de cantidades del caso que las dos
    puertas mueven, y el signo de cada una.
    """
    _needs_the_preview()
    puertas = ne.the_three_doors()["doors"]
    laboratorio = puertas["2_copia_con_testigo"]["per_case"]["gi_bleed_57m"]["quantities_moved"]
    ligada = puertas["3_adaptador_ligado_a_la_instantanea"]["per_case"]["gi_bleed_57m"]["quantities_moved"]
    assert sorted(laboratorio) == sorted(ligada), (sorted(laboratorio), sorted(ligada))
    for nombre in laboratorio:
        uno, otro = laboratorio[nombre]["diferencia"], ligada[nombre]["diferencia"]
        assert (uno > 0) == (otro > 0), (nombre, uno, otro)


def test_d4_el_vasopresor_sube_la_presion_y_empeora_el_relleno():
    """**Hallazgo clínico medido:** la presión comprada con vasoconstricción no es la presión recuperada.

    Con el vasopresor la presión sube y el relleno capilar **empeora** (+0,27 s) y el lactato **sube**; con la
    hemostasia la presión sube y el relleno **mejora** (-0,55 s) y el lactato baja. El núcleo distingue las dos cosas
    a través del mismo número de presión, y eso es lo que hace que el signo del relleno haya que protegerlo.
    """
    _needs_the_preview()
    vasopresor = ne.the_three_doors()["doors"]["3_adaptador_ligado_a_la_instantanea"]["per_case"]["gi_bleed_57m"]
    hemostasia = ne.the_crossed_controls()["controls"]["se_mueve_sin_que_exista_la_orden"]["layer_3_per_case"]
    con_presor = vasopresor["quantities_moved"]
    con_hemostasia = hemostasia["gi_bleed_57m"]["quantities_moved"]
    assert con_presor["sbp"]["diferencia"] > 0 and con_hemostasia["sbp"]["diferencia"] > 0
    assert con_presor["crt_s"]["diferencia"] > 0, con_presor["crt_s"]
    assert con_hemostasia["crt_s"]["diferencia"] < 0, con_hemostasia["crt_s"]
    assert con_presor["lactate"]["diferencia"] > 0 and con_hemostasia["lactate"]["diferencia"] < 0


# == E · los dos controles cruzados ============================================================================
def test_e1_solicitada_y_ejecutada_sin_mover_nada():
    """Capa 1 sí, capa 2 sí, capa 3 cero: contar las tres juntas daría una cifra falsa."""
    control = ne.the_crossed_controls()["controls"]["solicitada_y_ejecutada_sin_mover_nada"]
    assert control["layer_1_the_reader_understands_it"]["problem"] is None
    assert control["layer_1_the_reader_understands_it"]["rate_mcg_min"] == 10.0
    assert control["layer_2_the_engine_executes_it"] is True
    for caso, celda in control["layer_3_per_case"].items():
        assert celda["writers_built"] == 0 and celda["quantities_moved"] == {}, caso
        assert celda["declared_gaps"], caso          # el cero lleva su hueco declarado, no es silencio


def test_e2_se_mueve_sin_que_exista_la_orden():
    """La dirección contraria: un mecanismo del núcleo que el adaptador REGISTRADO mueve sin ninguna orden.

    No existe ninguna orden de hemostasia en el vocabulario del motor: el residente pide la interconsulta y el motor
    realiza la endoscopia por su propio reloj. La sonda de la matriz no lo ve porque le pasa `state=None`.
    """
    control = ne.the_crossed_controls()["controls"]["se_mueve_sin_que_exista_la_orden"]
    assert control["no_order_of_this_kind_exists"]["endoscopy_in_the_engines_action_vocabulary"] is False
    assert control["no_order_of_this_kind_exists"]["procedure_in_the_engines_action_vocabulary"] is False
    for caso, celda in control["layer_3_per_case"].items():
        assert celda["writer_types"] == ("endoscopic_hemostasis",), caso
        assert len(celda["quantities_moved"]) >= 8, (caso, sorted(celda["quantities_moved"]))


def test_e3_los_dos_controles_van_en_direcciones_opuestas():
    control = ne.the_crossed_controls()["controls"]
    sin_efecto = control["solicitada_y_ejecutada_sin_mover_nada"]["layer_3_per_case"]["gi_bleed_57m"]
    sin_orden = control["se_mueve_sin_que_exista_la_orden"]["layer_3_per_case"]["gi_bleed_57m"]
    assert sin_efecto["quantities_moved"] == {} and sin_orden["quantities_moved"] != {}
    assert sin_efecto["writers_built"] == 0 and sin_orden["writers_built"] == 1


# == F · la magnitud: ¿queda alguna por elegir? ================================================================
def test_f1_la_instantanea_ratificada_y_el_testigo_llevan_los_mismos_cuatro_numeros():
    """Lo que decide si cerrar `TD-910` exigiría **elegir una magnitud**. Medido campo por campo: no la exige."""
    puntos = ne.the_two_development_points()
    assert puntos["refused"] is None, puntos["refused"]
    assert puntos["identical"] is True, puntos["per_field"]
    assert puntos["snapshot_id"] == "COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1"
    assert puntos["snapshot_pins_the_core_witness"] == ne.WITNESS == "CENTER_REFERENCE"
    assert sorted(puntos["snapshot_values"]) == ["half_effect_rate_mcg_min", "offset_tau_min", "onset_tau_min",
                                                 "tone_gain"]
    for nombre, celda in puntos["per_field"].items():
        assert celda["same"] is True, (nombre, celda)


def test_f2_esta_capa_no_elige_ninguna_magnitud():
    """Nombrar el testigo no es elegirlo: ningún adaptador registrado lo declara y nada se calibró."""
    import runtime_shadow_families as fam
    declaran = [nombre for nombre, adaptador in fam.ADAPTERS.items()
                if adaptador.tone_support_witness is not None]
    assert declaran == [], declaran
    assert fam.ADAPTERS[ne.FAMILY].maps == ("fluid", "blood", "oxygen", "ppi")


# == G · la compuerta: una sola condición ======================================================================
@pytest.mark.real_core_lineage
def test_g1_la_compuerta_de_la_autoridad_ya_no_falla_por_el_linaje_y_sigue_nombrando_su_condicion():
    """*[2027-01-01, `TD-2754`: **INVERTIDA**.]* Afirmaba `granted is False` con `phase2_digest` como única
    condición fallida, y era cierto mientras el núcleo común activo fuera `CANDIDATE`. La certificación técnica de la
    Enmienda 8 cerró esa condición, así que con el entorno de desarrollo que este arnés construye las **diez**
    condiciones se cumplen y la compuerta concede. Eso **no enciende nada**: el diccionario del entorno es local, se
    pasa como argumento, `os.environ` no se toca (`test_g3`) y la concesión no está en `SUPPORTED_ACTIONS`
    (`test_g2`). Lo que la prueba protege --que la compuerta NOMBRE su condición fallida en vez de dejarla deducir, y
    que el linaje sea la condición que la decide-- se conserva entero y se mide donde la condición falla: con la
    lectura del linaje falseada a `CANDIDATE`. Marcada `real_core_lineage`: ve siempre el estado real.
    """
    from test_core_stage import declared_active_status
    import runtime_shadow as _rs
    import runtime_shadow_evidence as _ev
    certified = declared_active_status() == _rs.CERTIFIED
    compuerta = ne.the_norepinephrine_gate()

    def check(gate, accepted):
        assert gate["granted"] is accepted, gate
        assert len(gate["conditions"]) == 10
        assert gate["failing_conditions"] == (() if accepted else ("phase2_digest",)), gate
        if accepted:
            assert gate["reasons"] == () and all(gate["conditions"].values())
        else:
            assert any("not a certified member of the core lineage" in r for r in gate["reasons"])
            assert any("CANDIDATE" in r for r in gate["reasons"])

    check(compuerta, certified)
    with pytest.MonkeyPatch.context() as parche:
        _real, _activo = _ev.successor_status, _rs.CORE_LINEAGE[-1].version_id
        opposite = _rs.CANDIDATE if certified else _rs.CERTIFIED
        parche.setattr(_ev, "successor_status",
                       lambda entry: opposite if entry.version_id == _activo else _real(entry))
        _ev.core_lineage_cache_clear()
        check(ne.the_norepinephrine_gate(), not certified)
    _ev.core_lineage_cache_clear()



@pytest.mark.real_core_lineage
def test_g2_la_concesion_no_esta_en_las_acciones_soportadas_y_esta_capa_no_la_toca():
    """La concesión **lleva** la clase de acción; no la añade a `SUPPORTED_ACTIONS`. Esta capa no cambia ninguna."""
    import runtime_authority as ra
    compuerta = ne.the_norepinephrine_gate()
    assert compuerta["it_is_not_in_the_supported_actions"] is True
    assert "norepinephrine" not in ra.SUPPORTED_ACTIONS
    assert compuerta["live_grant_id"].startswith("GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V")


@pytest.mark.real_core_lineage
def test_g3_consultar_la_compuerta_no_enciende_ninguna_bandera():
    import os
    antes = {nombre: valor for nombre, valor in os.environ.items() if nombre.startswith("MRS_")}
    ne.the_norepinephrine_gate()
    despues = {nombre: valor for nombre, valor in os.environ.items() if nombre.startswith("MRS_")}
    assert antes == despues, (antes, despues)


def test_g4_la_compuerta_se_abre_cuando_y_solo_cuando_el_linaje_la_deja():
    """La medición en las DOS direcciones, sin forzar ninguna: el linaje es la única condición que se mueve."""
    compuerta = ne.the_norepinephrine_gate()
    if ne._lineage() is None:
        assert compuerta["granted"] is True and compuerta["failing_conditions"] == ()
    else:
        assert compuerta["granted"] is False and compuerta["failing_conditions"] == ("phase2_digest",)


# == H · la forma de espejo de las sondas publicadas ===========================================================
def test_h1_dos_sondas_de_la_matriz_prueban_una_forma_que_el_espejo_nunca_entrega():
    """**Defecto de medición declarado** (`TD-1750`, `TD-1751`), medido contra el vocabulario del motor."""
    formas = ne.the_mirror_shapes_of_the_published_probe()["per_probe"]
    for buena in ("dos_unidades_de_sangre", "un_litro_de_cristaloide", "oxigeno_al_40_por_ciento",
                  "inhibidor_de_bomba_de_protones"):
        assert formas[buena]["every_kind_is_one_the_engine_can_emit"] is True, buena
    assert formas["hemostasia_endoscopica"]["every_kind_is_one_the_engine_can_emit"] is False
    assert formas["hemostasia_endoscopica"]["probed"][0]["kind"] == "procedure"


def test_h2_la_sonda_de_norepinefrina_de_la_matriz_ya_entrega_la_forma_real():
    """Reparado en la fuente (`TD-1750`): el `kind` de la sonda es el `type` que el motor ejecuta."""
    import test_phase12_gi_matrix_analysis as matriz
    import runtime_tone_support as tono
    (kind, action, _extra), = matriz.ORDER_PROBES["norepinefrina_a_10_mcg_min"]
    assert kind == tono.ORDER_KIND == "norepinephrine"
    assert action["type"] == "norepinephrine" and action["operation"] == "start"
    assert action["rate"] == 10.0 and action["units"] == "mcg/min"
    formas = ne.the_mirror_shapes_of_the_published_probe()["per_probe"]
    fila = formas["norepinefrina_a_10_mcg_min"]["probed"][0]
    assert fila["the_engine_can_emit_this_type"] is True
    assert fila["the_tone_mapping_reads_this_kind"] is True
    assert fila["the_registered_adapter_maps_it"] is False


def test_h3_reparar_la_forma_no_mueve_la_cifra_publicada():
    """La reparación es de procedencia, no de cifra: el adaptador registrado sigue sin construir ningún escritor."""
    import test_phase12_gi_matrix_analysis as matriz
    fila = matriz.quantities_moved_by_each_order()["norepinefrina_a_10_mcg_min"]
    assert fila["reaches_the_mechanism"] is False
    assert fila["writers_built"] == 0 and fila["quantities_moved"] == ()
    assert fila["gaps"], "el cero sigue llevando su hueco declarado"


# == I · las cifras, sin forzarlas =============================================================================
def test_i1_las_cuatro_cifras_dicen_cada_una_que_cuenta():
    cifras = ne.the_counts()
    assert cifras["de_seis_por_el_camino_de_la_orden_en_el_adaptador_registrado"]["count"] == 4
    assert cifras["de_seis_por_el_mecanismo_en_el_adaptador_registrado"]["count"] == 5
    assert cifras["la_sexta_por_el_adaptador_registrado"]["count"] == 0
    assert "ninguna sustituye a otra" in cifras["not_optimised"]


def test_i2_la_sexta_por_la_puerta_ligada_sigue_al_linaje_y_no_a_la_concesion():
    cifras = ne.the_counts()["la_sexta_por_el_adaptador_ligado_a_las_instantaneas_ratificadas"]
    assert cifras["count"] == (1 if ne._lineage() is None else 0), (cifras["count"], ne._lineage())
    assert "compuerta" in cifras["and_only_in"]


# == J · el documento dice lo que la medición mide =============================================================
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
DOCUMENTO = "docs/PHASE14_NOREPINEPHRINE_MECHANISM.md"


def _documento() -> str:
    return (AQUI / DOCUMENTO).read_text(encoding="utf-8")


def test_j1_el_documento_trae_las_cifras_que_la_medicion_produce():
    """No es byte a byte --el documento no se genera-- pero ninguna cifra suya puede moverse en silencio."""
    texto = _documento()
    for cifra in ("4 / 6", "5 / 6", "0 / 1", "1 / 1"):
        assert cifra in texto, cifra
    puntos = ne.the_two_development_points()
    for campo in puntos["snapshot_values"]:
        assert f"`{campo}`" in texto, campo
    assert str(puntos["snapshot_values"]["tone_gain"]).replace(".", ",") in texto
    # The document described the then-live V12; it is a historical
    # explanation. The current grant must be its registered pure successor.
    import runtime_ne_grant as grants
    historic = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12"
    assert historic in texto and historic in grants.SUPERSEDED
    assert ne.the_norepinephrine_gate()["live_grant_id"] == grants.LIVE_GRANT_ID


def test_j2_el_documento_dice_que_nada_se_decidio_y_nombra_lo_que_no_toco():
    texto = _documento()
    for frase in ("No se registró ningún adaptador", "no se eligió ninguna magnitud",
                  "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`"):
        assert frase in texto, frase
    for nombre in ("`clinical_core/`", "`runtime_authority.py`", "`perfusion_view/grant.py`",
                   "`runtime_shadow_families.ADAPTERS`"):
        assert nombre in texto, nombre


@pytest.mark.real_core_lineage
def _lo_que_el_documento_dice_de_la_compuerta(texto: str, motivo) -> list:
    """Los desacuerdos entre lo que el documento publica de la compuerta y lo que la medición dice. Sólo lee.

    Es una función y no un `assert` suelto para que el control de no vacuidad pueda pasarle un texto con el veredicto
    al revés y comprobar que el predicado MUERDE.
    """
    problemas = []
    if motivo is None:
        if "| concedida | **sí**" not in texto:
            problemas.append("la compuerta concede y el documento no lo dice")
        if "condiciones que fallan, de **diez** | **0**" not in texto:
            problemas.append("la compuerta no falla en ninguna condición y el documento no publica el cero")
        for linea in texto.splitlines():
            if _RECHAZO in linea and "| **0** |" not in linea and not linea.startswith(">"):
                # puede aparecer como CONTRAFACTUAL rotulado, nunca como el estado de hoy
                if "con el linaje leído como `CANDIDATE`" not in texto or not linea.rstrip().endswith("|"):
                    problemas.append(f"publica el rechazo como estado de hoy: {linea.strip()[:90]}")
    else:
        if motivo not in texto:
            problemas.append("la compuerta rechaza y el documento no cita su motivo palabra por palabra")
        if "| concedida | **sí**" in texto:
            problemas.append("la compuerta rechaza y el documento dice que concede")
    return problemas


_RECHAZO = "is not a certified member of the core lineage"


def test_j3_el_documento_dice_del_linaje_lo_que_la_medicion_dice_y_nada_mas():
    """*[2027-01-01, `TD-2754`: **INVERTIDA**.]* Exigía que el documento citara palabra por palabra el motivo con que
    la compuerta rechazaba por el linaje. La certificación técnica de la Enmienda 8 hizo que no haya motivo, y un
    documento que siguiera publicando ese rechazo como el estado de hoy afirmaría algo falso. Lo que la prueba
    protege --que el documento no se separe de la medición en lo que dice del linaje-- se conserva y queda en las DOS
    direcciones, más estricto que antes: si hay motivo, tiene que estar citado entero y el documento no puede decir
    que concede; si no lo hay, el documento tiene que publicar el veredicto y el cero, y el texto del rechazo sólo
    puede aparecer rotulado como el contrafactual. El control de no vacuidad va al final.
    """
    texto = _documento()
    motivo = ne._lineage()
    assert _lo_que_el_documento_dice_de_la_compuerta(texto, motivo) == [], \
        _lo_que_el_documento_dice_de_la_compuerta(texto, motivo)
    # Control de no vacuidad, en las dos direcciones: el predicado muerde si el documento y la medición se separan.
    al_reves = texto.replace("| concedida | **sí**", "| concedida | **no**")
    assert _lo_que_el_documento_dice_de_la_compuerta(al_reves, motivo) != [], \
        "el predicado no mira el veredicto del documento y no protege nada"
    falso_motivo = f"the live common core X {_RECHAZO}: CANDIDATE (active_core_certified)"
    assert _lo_que_el_documento_dice_de_la_compuerta(texto, falso_motivo) != [], \
        "el predicado no mira el motivo de la medición y no protege nada"


def test_j4_el_documento_no_promete_lo_que_la_corrida_no_mide():
    """No puede decir que la sexta llegue por el adaptador registrado, ni que una autoridad esté concedida."""
    texto = _documento()
    assert "Por el adaptador **registrado**, **no**" in texto
    assert "no se puede abrir hoy" in texto
    for prohibido in ("autoridad concedida", "validado clínicamente con residentes", "listo para producción"):
        assert prohibido not in texto, prohibido


# == K · los controles positivos: las guardas muerden ==========================================================
def test_k1_la_autocomprobacion_muerde_si_un_adaptador_registrado_declarara_el_lector(monkeypatch):
    """Control positivo de `problems()`: si el registro cambiara bajo sus pies, lo diría en vez de callarlo."""
    _needs_the_preview()
    import runtime_shadow_families as fam
    import runtime_tone_support as tone
    copia = tone.with_tone_support(fam.ADAPTERS[ne.FAMILY], ne.WITNESS)
    monkeypatch.setitem(fam.ADAPTERS, ne.FAMILY, copia)
    for cache in (ne.the_three_doors, ne.reaches_the_core_mechanism, ne.the_crossed_controls, ne.the_counts):
        cache.cache_clear()
    try:
        hallado = ne.problems()
        assert any("EL_ADAPTADOR_REGISTRADO_DECLARA_EL_LECTOR" in item for item in hallado), hallado
    finally:
        monkeypatch.undo()
        for cache in (ne.the_three_doors, ne.reaches_the_core_mechanism, ne.the_crossed_controls, ne.the_counts):
            cache.cache_clear()
    assert ne.problems() == [], ne.problems()


def test_k2_la_medida_de_la_forma_de_espejo_muerde_con_un_kind_inventado(monkeypatch):
    """Control positivo: un `kind` que el motor no puede emitir sale marcado, no pasa inadvertido."""
    import test_phase12_gi_matrix_analysis as matriz
    inventada = {**matriz.ORDER_PROBES, "sonda_inventada": (("no_such_action_type", {"type": "x"}, {}),)}
    monkeypatch.setattr(matriz, "ORDER_PROBES", inventada)
    ne.the_mirror_shapes_of_the_published_probe.cache_clear()
    try:
        formas = ne.the_mirror_shapes_of_the_published_probe()["per_probe"]
        assert formas["sonda_inventada"]["every_kind_is_one_the_engine_can_emit"] is False
        assert formas["sonda_inventada"]["probed"][0]["the_tone_mapping_reads_this_kind"] is False
        assert formas["norepinefrina_a_10_mcg_min"]["every_kind_is_one_the_engine_can_emit"] is True
    finally:
        monkeypatch.undo()
        ne.the_mirror_shapes_of_the_published_probe.cache_clear()


def test_k3_la_cifra_no_se_puede_forzar_porque_el_nucleo_lo_impide_en_dos_sitios():
    """El mandato dice «sin forzar artificialmente estas cifras»; medido, la arquitectura no deja forzarla.

    Un mapeo no-op --representar la orden sin declarar el lector-- subiría la columna sin mover nada. El núcleo lanza
    en los dos sitios: el escritor no se construye sin sus tres magnitudes, y la corrida rechaza escribir el soporte
    con su lector UNSET.
    """
    porque = ne.why_the_count_cannot_be_forced()
    primero = porque["the_writer_refuses_without_its_magnitudes"]
    segundo = porque["the_run_refuses_with_the_reader_unset"]
    assert isinstance(primero, str) and "CoreInvariantError" in primero, primero
    assert "no value is approved" in primero, primero
    assert isinstance(segundo, str) and "ProvenanceError" in segundo, segundo
    assert "its reader is UNSET" in segundo and "nothing would read it" in segundo, segundo
