"""El lactato y la vía ácido-base de la hemorragia digestiva: la medición y su activación experimental.

Ejercita `test_gi_acid_lactate_analysis.py` (el arné de sólo lectura) y `gi_acid_lactate/` (la activación
experimental, apagada por omisión). No elige ninguna magnitud, no toca `clinical_core/`, el lector,
`family_engine.py`, las concesiones, las instantáneas ni ningún registro sellado, y no cambia el adaptador
registrado: `GI-D3` y `GI-D4` siguen abiertas, lo que estas pruebas comprueban explícitamente.
"""

from __future__ import annotations

import ast
import pathlib

import pytest

import gi_acid_lactate as act
import laboratory_site
import runtime_shadow_families as fam
import test_gi_acid_lactate_analysis as an
from clinical_core import derived as dv
from clinical_core import integration as ig
from clinical_core import oxygen_cascade as x8

RAIZ = pathlib.Path(__file__).resolve().parent
PUBLICA = {act.FLAG: act.MODE_PUBLISH}
LEE = {act.FLAG: act.MODE_READ}


# == A · las siete cantidades del punto 12, separadas y con identidad contra el núcleo ============================

def test_a1_las_siete_cantidades_se_leen_de_su_sitio_canonico_del_nucleo():
    """Las siete existen, cada una con su campo de la Enmienda 8, y ninguna se reimplementa aquí."""
    assert tuple(an.SIETE_ESLABONES) == ("entrega", "demanda", "extraccion", "metabolismo", "deuda",
                                         "produccion", "aclaramiento")
    for nombre, (campo, sitio, quien) in an.SIETE_ESLABONES.items():
        assert campo in x8.CascadeReading.__dataclass_fields__, (nombre, campo)
        assert "clinical_core" in sitio and quien == "MECANISMO_COMUN", nombre
    assert tuple(an.CUATRO_DEL_LACTATO) == ("basal", "exceso_de_llegada", "produccion",
                                            "capacidad_de_aclaramiento")


@pytest.mark.parametrize("caso", an.CASOS)
@pytest.mark.parametrize("escenario", (an.SIN_TRATAR, "sangre_2u_min10"))
def test_a2_las_identidades_de_la_enmienda_8_no_tienen_ni_un_problema(caso, escenario):
    """Cada separación reconstruye el valor del propio núcleo a la última cifra. Sin tolerancias."""
    assert an.problemas_de_identidad(caso, escenario, acido_base=True) == []


@pytest.mark.parametrize("caso", an.CASOS)
def test_a3_la_secuencia_corre_los_241_minutos_y_el_deficit_sube_sin_tratar(caso):
    seq = an.secuencia(caso, an.SIN_TRATAR, acido_base=True)
    assert len(seq["filas"]) == an.HORIZONTE_MAXIMO + 1
    filas = seq["filas"]
    assert filas[0]["metabolismo"] == 0.0
    assert filas[-1]["metabolismo"] > filas[60]["metabolismo"] > filas[0]["metabolismo"]
    # La deuda es un *stock*: acumula mientras hay déficit y no se salda a través de un minuto con déficit.
    assert filas[-1]["deuda"] > filas[120]["deuda"] > filas[60]["deuda"] > 0.0
    # Y la producción es la ganancia por la deuda, exactamente.
    assert filas[-1]["produccion"] == pytest.approx(seq["perfil"].debt_to_lactate_gain * filas[-1]["deuda"], rel=0, abs=0)


# == B · el lactato: los tres horizontes, sin tratar y tratado ====================================================

@pytest.mark.parametrize("caso", an.CASOS)
def test_b1_el_lactato_sin_tratar_sube_en_los_tres_horizontes_y_nunca_baja(caso):
    """No hay caída, sostenida ni de un minuto, en el curso sin tratar con el perfil comprometido."""
    seq = an.secuencia(caso, an.SIN_TRATAR, acido_base=False)
    lactato = [fila["lactato"] for fila in seq["filas"]]
    assert an._bajada_mas_larga(lactato)[0] == 0, "el lactato no baja en ningún minuto sin tratar"
    assert lactato[240] > lactato[120] > lactato[60] > lactato[0]


@pytest.mark.parametrize("caso", an.CASOS)
def test_b2_el_lactato_tratado_no_baja_por_debajo_del_de_llegada(caso):
    """Tratar no obliga al lactato a bajar: el exceso reversible declarado es 0, así que el basal ES el de llegada."""
    seq = an.secuencia(caso, "sangre_2u_min10", acido_base=False)
    lactato = [fila["lactato"] for fila in seq["filas"]]
    assert min(lactato) == lactato[0] == seq["anclas"].lactate
    assert float(seq["anclas"].arrival_lactate_excess) == 0.0
    assert dv.lactate_baseline(seq["anclas"]) == seq["anclas"].lactate


@pytest.mark.parametrize("caso", an.CASOS)
def test_b3_a_los_60_minutos_el_numero_que_el_residente_leeria_no_cambia(caso):
    """La consecuencia medida de `GI-D4`, comprobada sobre el decimal que el laboratorio heredado muestra."""
    seq = an.secuencia(caso, an.SIN_TRATAR, acido_base=False)
    mostrado = [fila["lactato_mostrado"] for fila in seq["filas"]]
    assert len(set(mostrado[:61])) == 1, "en 60 minutos el número mostrado no cambia ni una vez"
    assert mostrado[240] > mostrado[0], "a 240 minutos sí cambia"


# == C · la vía ácido-base: el núcleo la rehúsa y la copia la declara =============================================

def test_c1_el_adaptador_registrado_sigue_rehusando_el_gas_y_gi_d3_sigue_abierta():
    """La prueba que impide que esta etapa registre una aprobación docente que no existe."""
    registrado = fam.REGISTERED_ADAPTERS["gi_bleed"]
    assert dv.acid_base_active(registrado.profile(fam.COMMITTED)) is False
    assert getattr(registrado, "acid_base_declared", False) is False
    cobertura = an.cobertura_del_gas()
    assert cobertura["gi_bleed_57m", "registrado"] == "CoreInvariantError"
    assert cobertura["gi_bleed_72f", "registrado"] == "CoreInvariantError"
    assert cobertura["gi_bleed_57m", "con_acido_base"] == "LEIDO"
    assert cobertura["gi_bleed_72f", "con_acido_base"] == "LEIDO"


def test_c2_la_activacion_no_elige_ninguna_magnitud():
    """Las cuatro cantidades del perfil salen del candidato que el propio núcleo validó, dígito a dígito."""
    from clinical_core import acid_base
    for caso in act.CASES:
        declarado = act.configuration(caso)["declared"]
        assert declarado["acid_to_drive_gain"] == acid_base.VALIDATION_CANDIDATE[0]
        assert declarado["acid_clearance_tau_min"] == acid_base.VALIDATION_CANDIDATE[4]
        assert declarado["deficit_to_acid_gain"] == acid_base.VALIDATION_CANDIDATE[3] / acid_base.VALIDATION_CANDIDATE[4]
        assert act.configuration(caso)["registered_adapter_untouched"] is True


@pytest.mark.parametrize("caso", an.CASOS)
def test_c3_las_ocho_cantidades_respiratorias_son_ocho_y_ninguna_lee_el_lactato(caso):
    gas = an.gasometria(caso, an.SIN_TRATAR)
    assert len(an.OCHO_RESPIRATORIAS) == 8
    for nombre in an.OCHO_RESPIRATORIAS:
        assert nombre in gas["filas"][0], nombre
    primera = gas["filas"][0]
    # El pH es la ecuación, no un estado afinado: se reconstruye de sus dos términos.
    assert primera["ph"] == pytest.approx(dv.carbonic_ph(primera["bicarbonato"], primera["paco2"]), rel=0, abs=0)
    # Y la ventilación es el cociente declarado, no un número aparte.
    assert primera["ventilacion_alveolar"] == pytest.approx(
        dv.alveolar_ventilation(primera["frecuencia_respiratoria"], primera["frecuencia_intrinseca"],
                                primera["eficiencia"], primera["demanda_ventilatoria"]), rel=0, abs=0)


@pytest.mark.parametrize("caso", an.CASOS)
def test_c4_el_arribo_publicado_es_el_gas_que_el_caso_declara(caso):
    """La compuerta de fidelidad del arribo, que es lo que el asma NO pasa."""
    import runtime_respiratory_view as view
    verdicto = act.arrival_gate(caso)["fidelity"]["arrival_fidelity"]
    assert verdicto["fidelity"] == view.ARRIVAL_IS_THE_AUTHORED_ONE
    assert verdicto["error_mm_hg"] == 0.0 and verdicto["the_authored_patient"] is True


# == D · las prohibiciones del mandato, medidas en las dos configuraciones ========================================

@pytest.mark.parametrize("caso", an.CASOS)
def test_d1_sin_la_via_la_taquipnea_depende_EXCLUSIVAMENTE_del_lactato(caso):
    """El hallazgo que motiva el punto 13, medido con un pinchazo y no inferido del código."""
    medida = an.taquipnea_y_lactato(caso, acido_base=False)
    assert medida["pasa"] is False
    assert medida["minutos_en_que_la_frecuencia_sigue_al_lactato"] == (0, 60, 120, 240)
    assert medida["canal_W_en_el_curso"] == [0.0], "el otro canal de la frecuencia vale 0 en los 241 minutos"
    assert all(fila["delta"] > 0.0 for fila in medida["filas"])


@pytest.mark.parametrize("caso", an.CASOS)
def test_d2_con_la_via_la_frecuencia_no_se_mueve_ni_en_la_ultima_cifra_con_el_lactato(caso):
    medida = an.taquipnea_y_lactato(caso, acido_base=True)
    assert medida["pasa"] is True
    assert medida["minutos_en_que_la_frecuencia_sigue_al_lactato"] == ()
    assert all(fila["delta"] == 0.0 for fila in medida["filas"])


@pytest.mark.parametrize("caso", an.CASOS)
def test_d3_la_anemia_no_se_lee_como_desaturacion_en_ninguna_de_las_dos(caso):
    for acido_base in (False, True):
        veredicto = an.prohibiciones(caso, acido_base=acido_base)["veredictos"][an.ANEMIA_NO_ES_DESATURACION]
        assert veredicto["pasa"] is True
        assert len(veredicto["spo2_distintas"]) == 1, "la saturación no se mueve en 240 minutos sin tratar"
    control = an.control_hemoglobina_pinchada(caso)
    assert control["pasa"] is True, "una hemoglobina imposible baja el contenido y deja la saturación quieta"


@pytest.mark.parametrize("caso", an.CASOS)
def test_d4_con_la_via_el_ardor_acido_CAE_de_forma_sostenida_mientras_el_paciente_empeora(caso):
    """El defecto que esta etapa encontró: está medido, explicado y **no** reparado."""
    veredicto = an.prohibiciones(caso, acido_base=True)["veredictos"][an.CAIDA_SOSTENIDA]
    assert veredicto["pasa"] is False and veredicto["deficit_efectivo_sube"] is True
    assert veredicto["ardor_bajada_mas_larga_min"] >= an.MINUTOS_PARA_SOSTENIDA
    assert veredicto["ardor_desde_el_minuto"] == 0
    # Y el lactato, en cambio, no baja en ningún minuto: la prohibición del punto 12 la incumple el ÁCIDO, no él.
    assert veredicto["lactato_bajada_mas_larga_min"] == 0


@pytest.mark.parametrize("caso", an.CASOS)
def test_d5_el_mecanismo_de_esa_caida_es_el_deficit_de_equilibrio_y_se_nombra(caso):
    """No se acepta una caída sin explicar qué la produce: aquí se explica con su cifra y su minuto."""
    medida = an.deficit_de_equilibrio(caso)
    esperado = medida["ardor_de_llegada"] / 120.0 / (19.4 / 120.0)
    assert medida["deficit_de_equilibrio"] == pytest.approx(esperado, rel=1e-12)
    assert 0 < medida["minuto_del_minimo_del_ardor"] < medida["minuto_en_que_el_curso_lo_cruza"]
    assert medida["minuto_del_minimo_con_compuerta"] == 1, "la compuerta de la Enmienda 8 deja la caída en un minuto"


def test_d6_la_PaCO2_del_paciente_transfundido_SUBE_mientras_su_frecuencia_BAJA():
    """La segunda conducta que esta etapa encontró: recuperarse se lee como hipoventilación."""
    for caso in an.CASOS:
        gas = an.gasometria(caso, "sangre_2u_min10")
        paco2 = [fila["paco2"] for fila in gas["filas"]]
        frecuencia = [fila["frecuencia_respiratoria"] for fila in gas["filas"]]
        assert paco2[240] > paco2[120] > paco2[60] > paco2[0]
        assert frecuencia[240] < frecuencia[120] < frecuencia[60] < frecuencia[0]
        # Y la causa es el ancla: la PaCO2 que el modelo implica en reposo es hipercápnica.
        assert gas["filas"][0]["paco2_en_reposo"] > gas["perfil"].paco2_reference_mmhg


@pytest.mark.parametrize("caso", an.CASOS)
def test_d7_el_arribo_esta_sobredeterminado_y_las_tres_reconciliaciones_se_publican_juntas(caso):
    medida = an.arribo_sobredeterminado(caso)
    assert medida["exceso_sobre_la_referencia"] > 0.0
    assert tuple(medida["reconciliaciones"]) == an.RECONCILIACIONES
    # Ninguna es gratis: las tres tienen un coste y el documento las publica sin elegir.
    assert medida["reconciliaciones"][an.RECONCILIACIONES[1]]["queda_en"] > 30.0
    assert 0.0 < medida["reconciliaciones"][an.RECONCILIACIONES[2]]["queda_en"] < 1.0
    assert medida["reconciliaciones"][an.RECONCILIACIONES[2]]["desajuste_que_deja"] < 0.0


# == E · la compuerta de adecuación de la Enmienda 8: medida, no adoptada =========================================

@pytest.mark.parametrize("caso", an.CASOS)
def test_e1_la_reproduccion_fuera_del_nucleo_es_exacta(caso):
    """Sin esto, simular una regla candidata no probaría nada: el error exigido es 0,0 exacto."""
    for escenario in (an.SIN_TRATAR, "sangre_2u_min10"):
        rep = an.reproduccion_fuera_del_nucleo(caso, escenario)
        assert rep.error_maximo_lactato == 0.0 and rep.error_maximo_ardor == 0.0


def test_e2_la_regla_de_la_enmienda_8_existe_y_NINGUN_lector_del_nucleo_la_lee():
    """Medido por AST sobre las fuentes del núcleo, no afirmado: declararla hoy no cambiaría ni una cifra."""
    from clinical_core import derived
    assert derived.CoreProfile().lactate_clearance_adequacy_rule is None
    assert x8.NEW_PROFILE_FIELDS == ("lactate_clearance_adequacy_rule",)
    paquete = RAIZ / "clinical_core"
    lectores = sorted(ruta.name for ruta in paquete.glob("*.py")
                      if ruta.name != "oxygen_cascade.py" and ruta.name != "amendment_8.py"
                      and "lactate_clearance_adequacy_rule" in ruta.read_text(encoding="utf-8"))
    # `derived.py` lo DECLARA (el campo y su ficha del registro) y no lo LEE: ninguna función lo consulta.
    assert lectores == ["derived.py"], lectores
    arbol = ast.parse((paquete / "derived.py").read_text(encoding="utf-8"))
    dentro_de_funciones = [nodo for nodo in ast.walk(arbol)
                           if isinstance(nodo, ast.Attribute) and nodo.attr == "lactate_clearance_adequacy_rule"]
    assert dentro_de_funciones == [], "ninguna expresión de `derived.py` lee el campo"
    integracion = (paquete / "integration.py").read_text(encoding="utf-8")
    assert "oxygen_cascade" not in integracion, "el paso de integración no importa la cascada"


@pytest.mark.parametrize("caso", an.CASOS)
def test_e3_la_compuerta_arregla_la_caida_del_ardor_y_cuesta_bicarbonato(caso):
    """Lo que la regla cambiaría y lo que costaría, las dos cosas con su cifra. No se adopta."""
    medida = an.compuerta_de_adecuacion(caso)
    assert medida["bajada_mas_larga_del_ardor"]["sin_compuerta"] >= an.MINUTOS_PARA_SOSTENIDA
    assert medida["bajada_mas_larga_del_ardor"]["con_compuerta"] == 1
    # El lactato apenas se mueve a 60 minutos y mucho a 240: es el aviso del mandato anterior sobre los candidatos
    # medidos a 240 minutos, aquí medido en los tres horizontes.
    assert medida["lactato"][60]["diferencia"] < 0.02
    assert medida["lactato"][240]["diferencia"] > 1.0
    # Y el coste: el bicarbonato sin tratar a 240 minutos cae muy por debajo de lo que nadie ha revisado.
    assert medida["bicarbonato"][240]["con_compuerta"] < medida["bicarbonato"][240]["sin_compuerta"] - 5.0
    assert medida["bicarbonato"][60]["con_compuerta"] > 10.0


@pytest.mark.parametrize("caso", an.CASOS)
def test_e4_en_el_brazo_tratado_la_compuerta_deja_un_residuo_que_nadie_veria(caso):
    """La compuerta **no** es inerte en el brazo tratado, y la cifra dice por qué da igual.

    Primera lectura equivocada de esta etapa, corregida por la propia prueba: se escribió «inerte» porque el déficit
    se abole, y se abole **en el minuto 13**, no en el 0. Los trece minutos de déficit que hay antes de que la
    transfusión llegue sí cruzan la compuerta, y el exceso que dejan de aclarar se arrastra: **8,76 µmol/L**, idéntico
    en los dos pacientes hasta la décima cifra, que son cinco órdenes de magnitud por debajo del decimal que el
    laboratorio muestra. De modo que la compuerta sí toca el brazo tratado y **no cambia ningún número que alguien
    lea**, que es una afirmación distinta y más estrecha.
    """
    medida = an.compuerta_de_adecuacion(caso, "sangre_2u_min10")
    for horizonte in an.HORIZONTES:
        diferencia = medida["lactato"][horizonte]["diferencia"]
        assert 0.0 < diferencia < 1e-5, (horizonte, diferencia)
        sin, con = medida["lactato"][horizonte]["sin_compuerta"], medida["lactato"][horizonte]["con_compuerta"]
        assert laboratory_site.displayed("lactate_mmol_l", sin) == laboratory_site.displayed("lactate_mmol_l", con)


# == F · los controles negativos ==================================================================================

def test_f1_son_cuatro_controles_y_cada_uno_aisla_un_acoplamiento():
    assert tuple(an.CONTROLES) == ("produccion_apagada", "produccion_de_ardor_apagada", "lactato_pinchado",
                                   "hemoglobina_pinchada")


@pytest.mark.parametrize("caso", an.CASOS)
def test_f2_con_la_produccion_apagada_la_separacion_tratado_sin_tratar_es_exactamente_cero(caso):
    control = an.control_produccion_apagada(caso)
    assert control["apagada"]["maxima"] == 0.0
    assert control["viva"]["maxima"] > 0.0
    for horizonte in an.HORIZONTES:
        assert control["apagada"]["separacion"][horizonte] == 0.0


@pytest.mark.parametrize("caso", an.CASOS)
def test_f3_con_la_produccion_de_ardor_apagada_el_ardor_solo_se_aclara(caso):
    control = an.control_produccion_de_ardor_apagada(caso)
    assert control["apagada"]["minutos_que_suben"] == 0
    assert control["viva"]["minutos_que_suben"] > 0
    assert control["apagada"]["ardor"][240] < control["apagada"]["ardor"][0]


# == H · por qué la frecuencia respiratoria NO se transfiere todavía ==============================================

@pytest.mark.parametrize("caso", an.CASOS)
def test_h1_la_senal_terapeutica_del_nucleo_es_dos_ordenes_mas_pequena_que_la_heredada(caso):
    """La razón medida por la que esta etapa no transfiere `respiratory_rate`, ni siquiera con la vía declarada."""
    medida = an.senal_terapeutica_de_la_frecuencia(caso)
    assert medida["heredado"]["separacion"] == 7.0
    sin_via = medida["nucleo_sin_acido_base"]
    assert 0.0 < sin_via["separacion"] < 0.1, sin_via
    # Medido: 0,0636 /min en `57m` y 0,0874 en `72f`, contra 7 del heredado. El cociente es 110 y 80.
    assert medida["heredado"]["separacion"] / sin_via["separacion"] > 50.0, sin_via
    # Y con la vía la separación crece, pero la frecuencia del paciente que sangra BAJA, que es peor.
    con_via = medida["nucleo_con_acido_base"]
    assert con_via["separacion"] > sin_via["separacion"]
    assert con_via["sube_sin_tratar"] is False, "con la vía el paciente que sangra respira más despacio"
    assert sin_via["sube_sin_tratar"] is True


# == G · la activación experimental: apagada por omisión y falla cerrado ==========================================

def test_g1_apagada_por_omision_no_produce_ni_escribe_nada():
    assert act.mode({}) == act.MODE_OFF and act.enabled({}) is False
    assert act.mode({act.FLAG: "cualquier_cosa"}) == act.MODE_OFF
    configurado = act.configuration(act.CASES[0])
    estado = dv.arrival_state(configurado["anchors"], configurado["profile"])
    with pytest.raises(act.ActivationRefused) as fallo:
        act.minute(estado, configurado["anchors"], configurado["profile"], environ={})
    assert act.NOT_ENABLED in str(fallo.value)
    with pytest.raises(act.ActivationRefused):
        act.publish(estado, configurado["anchors"], configurado["profile"], {}, case_id=act.CASES[0], environ=LEE)


def test_g2_rehusa_por_su_nombre_un_caso_que_no_es_uno_de_los_dos():
    for caso in ("acs_70f_left_main", "asthma_24f", "", "gi_bleed_99x"):
        with pytest.raises(act.ActivationRefused) as fallo:
            act.configuration(caso)
        assert act.CASE_NOT_ADMITTED in str(fallo.value)


@pytest.mark.parametrize("caso", an.CASOS)
def test_g3_la_escritura_mueve_UNA_clave_y_se_revierte_byte_a_byte(caso):
    configurado = act.configuration(caso)
    trayectoria = ig.run(configurado["anchors"], configurado["adapter"].writers(caso, fam.COMMITTED), 60,
                         configurado["profile"])
    heredado = {"observable": {"sbp": 90, "respiratory_rate": 26}, "hidden": {"circulation": 0.8},
                "family_state": {"lactate": 4.4, "hemoglobin": 6.7}}
    antes = dict(heredado)
    despues = act.publish(trayectoria.states[60], configurado["anchors"], configurado["profile"], heredado,
                          case_id=caso, environ=PUBLICA)
    assert laboratory_site.moved_keys(antes, despues) == (laboratory_site.REGION_KEY,)
    assert laboratory_site.write_problems(antes, despues) == []
    assert laboratory_site.without_the_site(despues) == antes
    assert heredado == antes, "la escritura no muta el estado heredado"
    lectura = laboratory_site.read(despues, "lactate_mmol_l")
    assert lectura["is_the_patients_value"] is False and lectura["why_not"]
    assert lectura["provenance"]["case"] == caso and lectura["provenance"]["minute"] == 60
    assert laboratory_site.read(despues, "paco2_mm_hg") is not None


def test_g4_el_numero_escrito_es_el_del_nucleo_y_el_mostrado_es_el_que_el_residente_leeria():
    caso = act.CASES[0]
    configurado = act.configuration(caso)
    trayectoria = ig.run(configurado["anchors"], configurado["adapter"].writers(caso, fam.COMMITTED), 60,
                         configurado["profile"])
    leido = act.minute(trayectoria.states[60], configurado["anchors"], configurado["profile"], environ=LEE)
    del_nucleo = dv.derive(trayectoria.states[60], configurado["anchors"], configurado["profile"])
    assert leido["laboratory"]["lactate_mmol_l"] == del_nucleo.lactate
    assert laboratory_site.displayed("lactate_mmol_l", del_nucleo.lactate) == round(del_nucleo.lactate, 1)
    # Y ésa es la consecuencia de `GI-D4`: el número crudo se movió y el mostrado no.
    assert del_nucleo.lactate != configurado["anchors"].lactate
    assert laboratory_site.displayed("lactate_mmol_l", del_nucleo.lactate) == configurado["anchors"].lactate


def test_g5_no_es_una_sustitucion_y_lo_dice_con_las_seis_pruebas():
    pruebas = act.substitution_proofs()
    assert len(pruebas) == 6
    assert act.is_a_substitution() is False
    satisfechas = sorted(nombre for nombre, item in pruebas.items() if item["state"] == act.SATISFIED)
    faltan = sorted(nombre for nombre, item in pruebas.items() if item["state"] == act.NOT_SATISFIED)
    assert len(satisfechas) == 3 and len(faltan) == 3
    assert "el heredado dejo de gobernarlo" in faltan and "sus lectores usan ese valor" in faltan
    assert act.what_is_integrated()["integrado"].startswith("NO")
    for item in pruebas.values():
        assert item["why"].strip(), "una prueba sin razón no se puede leer"


def test_g6_tener_destino_sigue_sin_ser_tener_autoridad():
    assert laboratory_site.authority_problems(), "la lista de bloqueadores nunca está vacía"
    assert laboratory_site.grants_authority_over(tuple(act.LABORATORY_FIELDS)) is False
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_g7_el_paquete_solo_lo_importa_codigo_de_prueba():
    """La barrera que hace segura su exención de la guarda de aislamiento, comprobada aquí también."""
    from test_tree_sources import python_files
    lectores = sorted(ruta.relative_to(RAIZ).as_posix() for ruta in python_files(RAIZ)
                      if ruta.relative_to(RAIZ).parts[0] not in {".venv", ".claude", "gi_acid_lactate"}
                      and not ruta.name.startswith("test_") and "gi_acid_lactate" in ruta.read_text(encoding="utf-8"))
    assert lectores == [], lectores


def test_g8_el_censo_de_modulos_raiz_de_la_aplicacion_no_se_mueve():
    """Un paquete no es un módulo raíz: el censo sigue en 370 y la garantía de `TD-505` no se toca."""
    import test_physiology_provenance as prov
    assert prov.reader_census()["application_root_modules"] == 370
    assert (RAIZ / "gi_acid_lactate" / "__init__.py").exists()


def test_g9_lo_que_no_demuestra_esta_escrito():
    assert len(an.lo_que_no_demuestra()) >= 6
    assert len(act.what_this_layer_does_not_do()) >= 6
    estado = act.what_is_integrated()
    assert estado["validado_clinicamente"].startswith("NO")
    assert estado["validado_educativamente"].startswith("NO")
