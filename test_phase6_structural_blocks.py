"""Los dos bloqueos estructurales: medidos sobre pacientes completos, no ajustados al motor heredado.

Punto 2 del mandato del 2026-12-28. SÓLO LECTURA.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

import test_phase6_structural_blocks_analysis as sb

AQUI = Path(__file__).resolve().parent

#: 2026-12-28 (FD-A6-01). La mitad de este archivo corre la AUTORIDAD VIVA de desarrollo de presión de GI, y la décima
#: condición de su compuerta exige que el núcleo común activo sea un miembro **certificado** del linaje. Con la
#: Enmienda 6 recién abierta el registro dice `CANDIDATE`, así que la compuerta —correctamente— no concede y el
#: encuentro no avanza: las corridas salen vacías y las pruebas erraban con `IndexError`, que parece un defecto del
#: código y no lo es. Se declara la dependencia en vez de dejarla como error: sin la vista previa de certificación
#: estas pruebas se **saltan diciendo por qué**, y con ella corren enteras. No se relaja ninguna garantía —la
#: condición `certified` de la compuerta no se toca— y el salto desaparece solo cuando la etapa se certifique.
def _la_autoridad_viva_puede_abrir() -> bool:
    import runtime_shadow_evidence as ev
    return bool(ev.core_lineage_ok())


#: La condición se evalúa en tiempo de EJECUCIÓN, no al importar: la vista previa de certificación se instala desde
#: una fixture de sesión de pytest, así que un `skipif` de módulo la leería antes de que exista y saltaría siempre.
def _exige_linaje_aceptado() -> None:
    if not _la_autoridad_viva_puede_abrir():
        pytest.skip("la autoridad viva de desarrollo exige un núcleo CERTIFICADO y la etapa activa es CANDIDATE: "
                    "correr con MRS_CORE_CERTIFICATION_PREVIEW y -p test_core_certification_preview")


@pytest.fixture(scope="module")
def consciencia():
    return sb.consciousness_verdict()


@pytest.fixture(scope="module")
def transfusion():
    """Corre la autoridad viva de verdad. Una sola vez para todo el módulo: es el camino caro."""
    _exige_linaje_aceptado()
    return sb.transfusion_verdict()


# -- A · los dos bloqueos son los declarados ----------------------------------------------------------------------

def test_a1_son_los_dos_bloqueos_que_el_mandato_nombra():
    assert sb.BLOCKS == ("CONSCIOUSNESS_UNDER_TONE_UNRESOLVED", "STAGE_3B_TRANSFUSION_DIVERGENCE")


def test_a2_el_primero_lo_declara_el_repositorio_con_ese_nombre_exacto():
    """No es un nombre inventado para esta capa: la instantánea del tono lo declara."""
    import runtime_tone_snapshot as snapshot
    nombres = [x if isinstance(x, str) else str(x.get("id")) for x in snapshot.LIMITATIONS]
    assert "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED" in nombres, nombres


def test_a3_cada_veredicto_dice_de_dónde_sale_cada_serie():
    for clave in ("consciousness_series", "transfusion_live", "transfusion_reference", "room"):
        assert clave in sb.PROVENANCE and len(sb.PROVENANCE[clave]) > 20, clave


# -- B · la consciencia bajo tono: el monitor y el cerebro discrepan -----------------------------------------------

def test_b1_la_presion_sube_y_la_entrega_baja_en_TODOS_los_minutos_de_los_DOS_pacientes(consciencia):
    """El mecanismo. Si fallara en un solo minuto de un solo paciente, no sería un mecanismo sino una coincidencia."""
    assert consciencia["cases_where_the_mechanism_holds"] == ("gi_bleed_57m", "gi_bleed_72f")
    for caso, lectura in consciencia["readings"].items():
        assert lectura["minutes_pressure_higher"] == lectura["minutes_compared"], caso
        assert lectura["minutes_delivery_lower"] == lectura["minutes_compared"], caso
        assert lectura["minutes_compared"] == 6, caso


def test_b2_la_consciencia_sigue_a_la_entrega_y_no_a_la_presion(consciencia):
    """La lectura que resuelve el bloqueo: con la presión MÁS ALTA, el nivel es PEOR."""
    lectura = consciencia["readings"]["gi_bleed_57m"]
    assert lectura["pressure_gain_at_120"] > 0, "el vasopresor sí sube la presión"
    assert lectura["delivery_loss_at_120"] < 0, "y sí baja la entrega"
    assert lectura["level_cost_at_120"] > 0, "y el nivel de consciencia lo paga"
    assert lectura["the_level_pays_for_it"] is True


def test_b3_el_nivel_lo_paga_en_1_de_2_y_eso_se_dice_sin_disfrazarlo(consciencia):
    """La limitación: un mecanismo correcto cuya consecuencia no se ve no es un mecanismo dudoso."""
    assert consciencia["cases_where_the_level_pays_for_it"] == ("gi_bleed_57m",)
    assert consciencia["cases_total"] == 2
    limitacion = consciencia["limitation"]
    assert "2 de 2" in limitacion and "1 de 2" in limitacion
    assert "AMENDMENT_6_ARRIVAL_STATE" in limitacion


def test_b4_el_mecanismo_esta_explicado_por_fisiologia_publicada_y_no_por_un_numero(consciencia):
    fundamento = consciencia["published_grounding"]
    assert "poscarga" in fundamento and "entrega de oxígeno" in fundamento
    assert "flujo por contenido" in fundamento
    # y lo que el vasopresor NO hace, que es el punto entero
    assert "no añade ni volumen ni hemoglobina" in fundamento


def test_b5_el_bloqueo_queda_resuelto_sin_conceder_nada(consciencia):
    assert consciencia["resolves_the_block"] is True
    concedido = " ".join(consciencia["still_not_granted"])
    for nada in ("autoridad de consciencia", "semántica terminal", "visible al residente", "validación clínica"):
        assert nada in concedido, nada


# -- C · la transfusión: la correspondencia se mide paso a paso -----------------------------------------------------

def test_c1_el_nucleo_SI_responde_a_la_transfusion(transfusion):
    """El control del hallazgo: con la misma transfusión y otra tasa de pérdida, el relleno mejora 2,4 s."""
    assert transfusion["the_core_does_respond_to_transfusion"] is True
    referencia = transfusion["reference_rate"]
    assert referencia["rows"][0]["crt_s"] - min(f["crt_s"] for f in referencia["rows"]) > 2.0


def test_c2_las_dos_corridas_son_el_mismo_motor_a_dos_tasas_de_perdida(transfusion):
    tasas = transfusion["bleed_rates_ml_min"]
    assert tasas["historical_reference"] == sb.HISTORICAL_REFERENCE_RATE_ML_MIN
    assert tasas["live_authority"] > 3 * tasas["historical_reference"], tasas
    # y las dos dieron la MISMA transfusión
    assert transfusion["live_authority"]["rows"][-1]["transfused_ml"] == 600
    assert transfusion["reference_rate"]["rows"][-1]["transfused_ml"] == 600


def test_c3_el_relleno_sigue_al_balance_INTRAVASCULAR_en_todos_los_pasos(transfusion):
    """El mecanismo, comprobado paso a paso en las dos corridas: 11 pasos, 0 discrepancias."""
    total = 0
    for clave, lectura in transfusion["correspondence"].items():
        assert lectura["holds"], (clave, lectura["disagree"])
        total += lectura["steps"]
    assert total == 11, total


def test_c4_el_balance_TOTAL_no_habria_explicado_el_relleno(transfusion):
    """El control positivo de la elección de cantidad: al minuto 60 el total es positivo y el relleno es peor.

    Sin esta comprobación, «el relleno sigue al volumen» sería una frase que cualquier balance cumpliría.
    """
    balances = transfusion["balances_at_60"]
    viva = balances["live_authority"]
    assert viva["balance_ml"] > 0, "el balance total al minuto 60 es POSITIVO"
    assert viva["intravascular_balance_ml"] < viva["balance_ml"], "y el intravascular es menor"
    filas = {f["minute"]: f for f in transfusion["live_authority"]["rows"]}
    assert filas[60]["crt_s"] >= filas[15]["crt_s"], "y aun así el relleno no mejoró entre el minuto 15 y el 60"
    # el cristaloide redistribuyó fuera y el libro lo registra: por eso los dos balances difieren
    assert filas[60]["crystalloid_out_ml"] > 0


def test_c5_la_direccion_del_relleno_es_opuesta_entre_las_dos_corridas(transfusion):
    direccion = transfusion["refill_direction"]
    assert direccion["historical_reference"] == "improves"
    assert direccion["live_authority"] == "worsens"
    assert direccion["room"] == "improves", "la sala mejora, como el conjunto sellado ya mostraba"


def test_c6_la_pregunta_abierta_se_reformula_y_no_se_contesta_por_esta_capa(transfusion):
    """Lo que queda por decidir no es la respuesta del núcleo, sino la tasa contra la que se compara."""
    texto = transfusion["the_open_question_is_not_the_one_we_thought"]
    assert "tasa de sangrado" in texto
    assert "NO toma" in texto
    assert "decisión clínica" in texto


def test_c7_la_recomendacion_se_declara_como_del_modelado(transfusion):
    assert "del modelado, no una decisión clínica tomada" in transfusion["which_engine_is_defensible"]
    assert transfusion["resolves_the_block"] is True


# -- D · lo que el mandato prohíbe -----------------------------------------------------------------------------

def test_d1_nada_se_ajusto_para_reproducir_el_motor_heredado():
    """«no mediante ajustes destinados a reproducir el motor heredado». Se comprueba sobre el diff, no se declara."""
    import test_phase6_transition_analysis as tr
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True,
                            cwd=str(AQUI)).stdout
    tocados = [l for l in salida.split() if l]
    # Ver `test_phase6_transition_analysis.undeclared_edits`: del núcleo sólo lo que la etapa activa declara, y el
    # lector, el motor heredado y las instantáneas siguen prohibidos sin excepción.
    assert tr.undeclared_edits(tocados, forbidden=("family_engine.py", "family_parser.py",
                                                  "active_order_context.py", "runtime_pressure_snapshot.py",
                                                  "runtime_tone_snapshot.py", "clinical_cases.py")) == [], tocados


def test_d2_esta_capa_no_declara_ninguna_magnitud_propia():
    """La única constante que nombra es la tasa de referencia histórica, que LEE de lo ya declarado."""
    fuente = (AQUI / "test_phase6_structural_blocks_analysis.py").read_text(encoding="utf-8")
    assert "HISTORICAL_REFERENCE_RATE_ML_MIN = 2.5" in fuente
    assert "referencia histórica de desarrollo" in fuente
    assert "No se elige aquí ni se cambia" in fuente


def test_d3_no_se_escribio_ningun_registro():
    import historical_records as hr
    assert hr.index_problems() == [], hr.index_problems()


def test_d4_lo_que_esto_no_es_esta_dicho():
    _exige_linaje_aceptado()  # `summary()` compone el veredicto de la transfusión, que corre la autoridad viva
    no_es = sb.summary()["this_is_not"]
    texto = " ".join(no_es)
    for nada in ("ajuste para reproducir el motor heredado", "calibración", "elección de magnitud",
                 "validación clínica", "nada ejecutable cambió"):
        assert nada in texto, nada
