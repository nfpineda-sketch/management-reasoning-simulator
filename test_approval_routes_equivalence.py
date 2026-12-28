"""Las dos rutas de aprobación piden lo mismo, comprobado, y la una y la otra se abren con un diccionario.

Arnés de **sólo lectura**. No concede ninguna etapa, no aprueba ningún marco, no construye ningún almacén de
decisiones, no toca `clinical_core/`, el lector ni ningún registro sellado, y no cambia ninguna pantalla.

QUÉ HUECO CIERRA. `TD-251` midió una asimetría: el campo `approval` del diccionario de programa se creía una
aprobación falsificada y la **escalera** de seis etapas no. `FD-CURR4-05` la cerró: `approval_of` ya no lee el campo
suelto y exige la **decisión**, y el registro de deuda afirma que «las dos rutas piden hoy lo mismo, que era el punto».
`TD-361` quedó abierta porque esa decisión sigue siendo **un diccionario que el llamador trae**.

Esa afirmación estaba **escrita y no medida**. Esto la mide, y mide el residuo con precisión.

LO QUE RESULTA, Y NO ERA LO QUE EL REGISTRO DECÍA
  * **Una decisión bien formada, sola, NO concede nada a ningún programa publicado.** Los tres —Urgencia, Interna y
    Hospital Medicine— llevan `approval = "NOT_APPROVED_FOR_ASSESSMENT"`, que **está** entre los niveles, de modo que la
    regla «una pretensión en desacuerdo con su decisión no concede nada» la deja en cero. Para forjar un nivel hacen
    falta **dos** ediciones coordinadas, no una: la decisión y el campo. El residuo de `TD-361` es real y **más
    estrecho** de lo que el registro de deuda dice.
  * **La escalera pide MÁS que el registro, en dos cosas.** Exige evidencia **propia de cada etapa** —la primera, por
    ejemplo, pide `behaviors_bound`, `behaviors_declared` y `gaps_declared`— y exige el **escalón**: la etapa que la
    decisión nombra sólo se abre si las anteriores están concedidas. `approval_of` no tiene escalón: una sola decisión
    da el nivel más alto directamente. Así que «las dos rutas piden hoy lo mismo» **no es exacto**: piden lo mismo en
    los cinco campos comunes y la escalera pide dos cosas más.
  * **La diferencia de fondo, y es el modelo de la reparación**: la decisión de la escalera es un **tipo que valida al
    construirse** —una decisión mal formada ni siquiera llega a existir—, mientras que la del registro es un
    **diccionario sin tipo** que se construye igual y que la lectura se limita a ignorar. Las dos fallan cerrado; una
    lo hace antes.
  * Donde se solapan, coinciden campo por campo: identificador, fecha con forma `AAAA-MM-DD`, quién decidió, alcance
    que nombra a **este** programa, y la evidencia que el nivel pide; y una decisión copiada de otro programa no abre
    ninguna de las dos.

LO QUE NO RESUELVE. Dónde viven las decisiones docentes, y si hacen falta firma o almacén, es decisión de arquitectura
y de gobernanza. Aquí no se construye ninguno.
"""
from __future__ import annotations

import pytest

import curricular_registry as cr
import test_curriculum_stage_ladder_analysis as lad

PROGRAMA = cr.EMERGENCY_MEDICINE
NIVEL_FORMATIVO = "APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK"
NIVEL_INSTRUMENTO = "APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT"


def _decision(grants: str = NIVEL_FORMATIVO, **cambios) -> dict:
    """Una decisión bien formada para el nivel pedido: exactamente lo que `approval_decision_of` exige."""
    evidencia = {"program_id": PROGRAMA}
    for nombre in cr.APPROVAL_DECISION_EVIDENCE[grants]:
        evidencia.setdefault(nombre, f"declarado para la medición ({nombre})")
    dicho = {"decision_id": "MEDICION-2026-12-28", "decided_on": "2026-12-28",
             "decided_by": "la medición, que no es nadie", "scope": PROGRAMA,
             "grants": grants, "evidence": evidencia}
    dicho.update(cambios)
    return dicho


def _programa_con(decision: dict | None, **cambios) -> dict:
    base = dict(cr.emergency_medicine())
    base["program_id"] = PROGRAMA
    if decision is not None:
        base["approval_decision"] = decision
    base.update(cambios)
    return base


# == 1 · el estado de partida ======================================================================================
def test_a1_el_programa_publicado_no_lleva_ninguna_aprobacion():
    assert cr.approval_of(cr.emergency_medicine()) == cr.NOT_APPROVED
    assert cr.approval_decision_of(cr.emergency_medicine()) is None


def test_a2_y_la_escalera_publicada_deja_las_seis_etapas_sin_conceder():
    escalera = lad.ladder_for(PROGRAMA)
    assert escalera.granted() == (), escalera.granted()
    for etapa in lad.STAGES:
        assert escalera.state(etapa) == lad.NOT_GRANTED, etapa


# == 2 · una decisión sola no abre un programa publicado: hacen falta dos ediciones ================================
def test_b1_una_decision_bien_formada_sola_NO_concede_nada_a_un_programa_publicado():
    """Porque el programa publicado declara `NOT_APPROVED_FOR_ASSESSMENT`, que está entre los niveles, y una
    pretensión en desacuerdo con su propia decisión no concede nada."""
    assert cr.approval_of(_programa_con(_decision())) == cr.NOT_APPROVED


def test_b2_los_TRES_programas_publicados_llevan_ese_campo_bloqueante():
    for program_id, program in cr.programs().items():
        dicho = dict(program).get("approval")
        assert dicho == cr.NOT_APPROVED, (program_id, dicho)
        assert dicho in cr.APPROVAL_LEVELS, (program_id, dicho)


def test_b3_el_residuo_existe_pero_pide_DOS_ediciones_coordinadas():
    """Quitar el campo (o ponerlo de acuerdo) **y** traer la decisión: entonces sí concede. Ése es `TD-361`."""
    sin_campo = _programa_con(_decision())
    sin_campo.pop("approval", None)
    sin_campo["document"] = {clave: valor for clave, valor in dict(sin_campo.get("document") or {}).items()
                             if clave != "approval"}
    assert cr.approval_of(sin_campo) == NIVEL_FORMATIVO

    de_acuerdo = _programa_con(_decision(), approval=NIVEL_FORMATIVO)
    de_acuerdo["document"] = {**dict(de_acuerdo.get("document") or {}), "approval": NIVEL_FORMATIVO}
    assert cr.approval_of(de_acuerdo) == NIVEL_FORMATIVO


def test_b4_y_entonces_da_el_nivel_mas_alto_sin_pasar_por_el_anterior():
    """`approval_of` no tiene escalón, a diferencia de la escalera."""
    programa = _programa_con(_decision(NIVEL_INSTRUMENTO))
    programa.pop("approval", None)
    programa["document"] = {clave: valor for clave, valor in dict(programa.get("document") or {}).items()
                            if clave != "approval"}
    assert cr.approval_of(programa) == NIVEL_INSTRUMENTO


# == 3 · lo que las dos rutas piden, comparado campo por campo =====================================================
def _sin_campo_bloqueante(decision: dict) -> dict:
    """El programa con su decisión y SIN la pretensión que lo bloquea: así se mide qué pide la decisión misma."""
    programa = _programa_con(decision)
    programa.pop("approval", None)
    programa["document"] = {clave: valor for clave, valor in dict(programa.get("document") or {}).items()
                            if clave != "approval"}
    return programa


@pytest.mark.parametrize("campo", list(cr.APPROVAL_DECISION_FIELDS))
def test_c1_quitar_cualquier_campo_de_la_decision_no_concede_nada(campo):
    decision = _decision()
    decision[campo] = ""
    assert cr.approval_of(_sin_campo_bloqueante(decision)) == cr.NOT_APPROVED


def test_c2_una_fecha_sin_forma_no_concede_nada():
    for fecha in ("28-12-2026", "2026-12", "ayer", "20261228"):
        assert cr.approval_of(_sin_campo_bloqueante(_decision(decided_on=fecha))) == cr.NOT_APPROVED, fecha


def test_c3_una_decision_copiada_de_otro_programa_no_concede_nada_aqui():
    decision = _decision()
    decision["evidence"] = {**decision["evidence"], "program_id": cr.INTERNAL_MEDICINE}
    assert cr.approval_of(_sin_campo_bloqueante(decision)) == cr.NOT_APPROVED


@pytest.mark.parametrize("campo", list(cr.APPROVAL_DECISION_EVIDENCE[NIVEL_FORMATIVO]))
def test_c4_falta_de_la_evidencia_que_el_nivel_pide_no_concede_nada(campo):
    decision = _decision()
    decision["evidence"] = {clave: valor for clave, valor in decision["evidence"].items() if clave != campo}
    assert cr.approval_of(_sin_campo_bloqueante(decision)) == cr.NOT_APPROVED


def test_c5_un_campo_approval_que_contradice_su_propia_decision_no_concede_nada():
    """Lo que `TD-251` cerró: el campo es una pretensión, y una pretensión en desacuerdo anula."""
    programa = _programa_con(_decision(), approval=NIVEL_INSTRUMENTO)
    assert cr.approval_of(programa) == cr.NOT_APPROVED


def test_c6_y_el_campo_solo_sin_decision_ya_no_concede_nada():
    assert cr.approval_of(_programa_con(None, approval=NIVEL_INSTRUMENTO)) == cr.NOT_APPROVED


# == 4 · la escalera pide lo mismo, y además dos cosas que la otra ruta no ========================================
def _decision_de_etapa(etapa: str, scope: str = PROGRAMA, program_id: str = PROGRAMA) -> "lad.Decision":
    """Una decisión bien formada para una etapa: los cinco campos comunes MÁS la evidencia propia de esa etapa."""
    evidencia = {}
    for nombre in lad.STAGE_MEANING[etapa]["evidence_required"]:
        evidencia[nombre] = program_id if nombre == "program_id" else f"declarado para la medición ({nombre})"
    return lad.Decision(stage=etapa, decision_id=f"MEDICION-{etapa}", decided_on="2026-12-28",
                        decided_by="la medición, que no es nadie", scope=scope, evidence=evidencia)


def test_d1_la_escalera_tambien_se_abre_con_una_decision_bien_formada():
    escalera = lad.ladder_for(PROGRAMA)
    abierta = lad.grant(escalera, _decision_de_etapa(lad.STAGES[0]))
    assert abierta.state(lad.STAGES[0]) == lad.GRANTED
    # y la de entrada no cambió: conceder devuelve otra escalera
    assert escalera.state(lad.STAGES[0]) == lad.NOT_GRANTED


def test_d2_pero_exige_evidencia_PROPIA_de_cada_etapa_y_la_otra_ruta_no():
    """Primera diferencia, y es más fuerte de lo que parecía: los cinco campos comunes no bastan, cada etapa pide los
    suyos, y la decisión **ni siquiera se puede construir** sin ellos --el tipo valida al construirse, no al conceder--.
    En la otra ruta, un diccionario mal formado se construye igual y simplemente se ignora."""
    with pytest.raises(lad.StageError):
        lad.Decision(stage=lad.STAGES[0], decision_id="MEDICION-FLOJA", decided_on="2026-12-28",
                     decided_by="la medición", scope=PROGRAMA, evidence={"program_id": PROGRAMA})
    # la otra ruta sí construye el diccionario mal formado, y responde que no concede nada
    flojo = _decision()
    flojo["evidence"] = {"program_id": PROGRAMA}
    assert isinstance(flojo, dict)
    assert cr.approval_of(_sin_campo_bloqueante(flojo)) == cr.NOT_APPROVED
    # y cada etapa pide cosas distintas: no es una lista única
    exigencias = {etapa: tuple(lad.STAGE_MEANING[etapa]["evidence_required"]) for etapa in lad.STAGES}
    assert len(set(exigencias.values())) > 1, exigencias


def test_d3_y_exige_el_ESCALON_mientras_que_la_otra_ruta_no():
    """Segunda diferencia: la etapa que la decisión nombra no se abre si las anteriores no están concedidas."""
    escalera = lad.ladder_for(PROGRAMA)
    with pytest.raises(lad.StageError):
        lad.grant(escalera, _decision_de_etapa(lad.STAGES[2]))
    # mientras que `approval_of` da el nivel más alto sin el anterior (medido en §2)
    programa = _sin_campo_bloqueante(_decision(NIVEL_INSTRUMENTO))
    assert cr.approval_of(programa) == NIVEL_INSTRUMENTO


def test_d4_una_decision_de_otro_programa_tampoco_abre_la_escalera():
    escalera = lad.ladder_for(PROGRAMA)
    with pytest.raises(lad.StageError):
        lad.grant(escalera, _decision_de_etapa(lad.STAGES[0], scope=cr.INTERNAL_MEDICINE,
                                               program_id=cr.INTERNAL_MEDICINE))


def test_d5_tener_las_anteriores_no_concede_la_siguiente():
    """Lo que `FD-CURR3` ya midió, comprobado aquí sobre la misma escalera: con cinco concedidas, la sexta sigue
    cerrada hasta que una decisión la nombre."""
    escalera = lad.ladder_for(PROGRAMA)
    for etapa in lad.STAGES[:5]:
        escalera = lad.grant(escalera, _decision_de_etapa(etapa))
    assert escalera.state(lad.STAGES[5]) == lad.NOT_GRANTED
    assert len(escalera.granted()) == 5, escalera.granted()


# == 5 · este arnés no concede nada ================================================================================
def test_e1_el_registro_publicado_queda_como_estaba():
    assert cr.approval_of(cr.emergency_medicine()) == cr.NOT_APPROVED
    assert lad.ladder_for(PROGRAMA).granted() == ()


def test_e2_y_no_construye_ningun_almacen_de_decisiones():
    """`TD-361` sigue abierta a propósito: dónde viven las decisiones es arquitectura y gobernanza."""
    assert not hasattr(cr, "decision_store")
    assert not hasattr(cr, "record_decision")
