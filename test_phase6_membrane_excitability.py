"""El calcio actúa sobre el umbral, el potasio sobre el reposo, y lo desconocido no es lo normal.

Punto 3 del mandato del 2026-12-28. SÓLO LECTURA: no escribe canales, no elige magnitudes, no toca `clinical_core/`.
"""
from __future__ import annotations

import pytest

import phase5_families.bradycardia as fam
import phase6_mechanisms.bradycardia as mech
import phase6_mechanisms.membrane_excitability as mem


# -- A · los tres estados del potasio ------------------------------------------------------------------------------

def test_a1_son_tres_estados_y_lo_desconocido_no_es_lo_normal():
    """La distinción que el mandato exige conservar. El nombre mismo lo dice."""
    assert len(mem.K_STATES) == 3
    assert mem.K_UNKNOWN == "UNKNOWN_NOT_A_NORMAL_VALUE"
    assert mem.K_DECLARED != mem.K_UNKNOWN != mem.K_CANDIDATE
    assert "CANDIDATE" in mem.K_CANDIDATE and "NOT_A_NORMAL" in mem.K_UNKNOWN


def test_a2_un_caso_sin_potasio_queda_desconocido_y_no_en_el_valor_neutro():
    """El defecto que el mandato nombra, reparado: antes se sustituía por 4,2."""
    for case_id in fam.CASES:
        estado = fam.potassium_state(case_id)
        if case_id == "bradycardia_hyperk_63m":
            assert estado["state"] == fam.K_DECLARED and estado["k_mmol_l"] == 7.6
            assert estado["readable"] is True
        else:
            assert estado["state"] == fam.K_UNKNOWN, case_id
            assert estado["k_mmol_l"] is None, case_id
            assert estado["readable"] is False, case_id
            assert estado["k_mmol_l"] != fam.NEUTRAL_K_MMOL_L


def test_a3_con_el_potasio_desconocido_su_via_no_se_lee():
    """No se sustituye y no se inventa: la conducción sale sólo de las vías que tienen entrada, y se dice cuál falta."""
    lectura = fam.conduction_reading("bradycardia_ccb_68m")
    assert lectura["potassium_pathway_not_read"] is True
    assert lectura["potassium_mmol_l"] is None
    assert lectura["membrane"] is None and lectura["membrane_impairment"] is None
    assert lectura["potassium_signals"] is None
    assert "potassium_membrane" not in lectura["pathways_read"]
    assert "pharmacological_blockade" in lectura["pathways_read"]


def test_a4_cada_caso_dice_que_vias_se_leyeron():
    esperado = {
        "bradycardia_ccb_68m": ("pharmacological_blockade",),
        "bradycardia_bb_54f": ("pharmacological_blockade",),
        "bradycardia_avb3_78f": ("structural_block",),
        "bradycardia_hyperk_63m": ("potassium_membrane",),
    }
    for case_id, vias in esperado.items():
        assert fam.conduction_reading(case_id)["pathways_read"] == vias, case_id


def test_a5_el_estado_desconocido_dice_que_lo_haria_legible():
    estado = fam.potassium_state("bradycardia_ccb_68m")
    abre = estado["what_would_make_it_readable"]
    assert "que el caso lo declare" in abre
    assert "candidato, no dato" in abre, "un estado candidato NO es un dato"


# -- B · el mecanismo: dos extremos, dos intervenciones -------------------------------------------------------------

def test_b1_el_potasio_mueve_el_reposo_y_no_el_umbral():
    bajo = mem.excitability_gap(5.5)
    alto = mem.excitability_gap(8.5)
    assert alto["resting_mv"] > bajo["resting_mv"], "menos negativo cuanto más alto el potasio"
    assert alto["threshold_mv"] == bajo["threshold_mv"], "el potasio no mueve el umbral"
    assert alto["gap_mv"] < bajo["gap_mv"], "la distancia se estrecha"


def test_b2_el_calcio_mueve_el_umbral_y_no_el_reposo():
    sin_calcio = mem.excitability_gap(7.6, 0.0)
    con_calcio = mem.excitability_gap(7.6, 1.0)
    assert con_calcio["resting_mv"] == sin_calcio["resting_mv"], "el calcio NO mueve el potencial de reposo"
    assert con_calcio["threshold_mv"] > sin_calcio["threshold_mv"], "desplaza el umbral"
    assert con_calcio["gap_mv"] > sin_calcio["gap_mv"], "restablece la distancia"
    assert con_calcio["potassium_mmol_l"] == sin_calcio["potassium_mmol_l"] == 7.6


def test_b3_el_calcio_no_baja_el_potasio_en_ninguna_lectura():
    """La distinción que el mandato pide, hecha cumplir: lo exige el objeto y lo exige la lectura."""
    with pytest.raises(mem.MembraneError):
        mem.CalciumDose(minute=5, changes_potassium=True)
    assert mem.CalciumDose(minute=5).changes_potassium is False
    for minuto in (4, 7, 20, 40):
        lectura = fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=minuto)
        assert lectura["potassium_mmol_l"] == 7.6, "el potasio sigue igual con el calcio puesto"
        assert lectura["calcium_changes_potassium"] is False
    # y el calcio no está entre lo que mueve el potasio
    for nombre in fam.MEMBRANE_STABILISERS:
        assert nombre not in fam.POTASSIUM_MOVERS


def test_b4_la_conduccion_se_recupera_con_el_potasio_todavia_alto_y_vuelve_a_caer():
    """La firma clínica del calcio: compra tiempo sobre la membrana y no corrige la causa."""
    curso = [(m, fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=m))
             for m in (4, 7, 20, 40)]
    antes, pleno, sostenido, agotado = (c[1] for c in curso)
    assert antes["conduction_impairment"] > 0.0
    assert pleno["conduction_impairment"] < antes["conduction_impairment"], "mejora en minutos"
    assert sostenido["conduction_impairment"] == pleno["conduction_impairment"], "se sostiene"
    assert agotado["conduction_impairment"] == antes["conduction_impairment"], "se agota y vuelve a caer"
    assert all(c[1]["potassium_mmol_l"] == 7.6 for c in curso), "y el potasio nunca se movió"


def test_b5_el_calcio_antes_de_darse_no_tiene_efecto():
    assert mem.calcium_effect_at(None, 10) == 0.0
    assert mem.calcium_effect_at(10, 5) == 0.0
    assert mem.calcium_effect_at(10, 10) == 0.0


def test_b6_el_efecto_sube_se_sostiene_y_cae():
    witness = mem.DEFAULT_WITNESS
    duracion = mem.CALCIUM_DURATION_MIN[witness]
    assert mem.calcium_effect_at(0, mem.CALCIUM_ONSET_MIN - 1, witness) < 1.0, "sube"
    assert mem.calcium_effect_at(0, mem.CALCIUM_ONSET_MIN, witness) == 1.0, "pleno"
    assert mem.calcium_effect_at(0, duracion - 1, witness) == 1.0, "se sostiene"
    assert mem.calcium_effect_at(0, duracion, witness) == 0.0, "se agota"


# -- C · evidencia y decisión de modelado, separadas ------------------------------------------------------------

def test_c1_cada_cantidad_dice_si_es_mecanismo_establecido_o_decision_de_modelado():
    for clave, grado in mem.GROUNDING.items():
        assert grado in (mem.ESTABLISHED, mem.REASONED, mem.PROVISIONAL), (clave, grado)
    establecidos = [k for k, v in mem.GROUNDING.items() if v == mem.ESTABLISHED]
    provisionales = [k for k, v in mem.GROUNDING.items() if v == mem.PROVISIONAL]
    assert len(establecidos) == 4 and len(provisionales) == 4
    # lo establecido es el MECANISMO; lo provisional es cada MAGNITUD. Ninguna magnitud se declara establecida.
    for clave in ("resting_shift_slope", "threshold_shift_size", "calcium_onset_and_duration",
                  "resting_shift_starts_at"):
        assert mem.GROUNDING[clave] == mem.PROVISIONAL, clave


def test_c2_que_el_mecanismo_este_establecido_no_elige_ninguna_magnitud():
    """Las cuatro magnitudes tienen tres testigos y los tres dan lecturas distintas."""
    for k in (6.5, 7.6, 8.5):
        vistos = {w: mem.conduction_impairment_from_membrane(k, 0.0, w) for w in mem.WITNESS_NAMES}
        assert len(set(vistos.values())) == 3, (k, vistos)
    assert "ninguno elegido" in mem.what_this_is_not()[0]


def test_c3_un_testigo_desconocido_falla_cerrado():
    for llamada in (lambda: mem.resting_potential_mv(7.0, "MEDIUM"),
                    lambda: mem.threshold_potential_mv(1.0, "MEDIUM"),
                    lambda: mem.calcium_effect_at(1, 2, "MEDIUM")):
        with pytest.raises(mem.MembraneError):
            llamada()


# -- D · la contradicción entre las dos lecturas, declarada y no resuelta ------------------------------------------

def test_d1_hay_dos_lecturas_de_la_misma_cantidad_y_ninguna_se_elige_aqui():
    """«Si dos fuentes se contradicen, señalar la contradicción y pedir decisión»: se señala, no se elige."""
    dos = mem.TWO_READINGS_OF_THE_SAME_QUANTITY
    assert len(dos["readings"]) == 2
    assert dos["chosen"] is None
    assert dos["this_layer_does_not_choose"] is True
    assert "decisión clínica, no técnica" in dos["decision_needed"]


def test_d2_coinciden_en_el_umbral_y_divergen_por_encima():
    """Medido, no declarado."""
    assert mech.potassium_signals(5.5)["hyperkalaemia"] == 0.0
    assert mem.conduction_impairment_from_membrane(5.5) == 0.0
    for k in (6.5, 7.6, 8.5, 9.0):
        rampa = mech.potassium_signals(k)["hyperkalaemia"]
        membrana = mem.conduction_impairment_from_membrane(k)
        assert membrana < rampa, (k, rampa, membrana)


def test_d3_ningun_testigo_de_la_membrana_llega_al_bloqueo_completo_en_el_limite_del_canal():
    """El hallazgo material del extremo alto, que es lo que hace de esto una decisión y no un detalle."""
    tope = fam.K_BOUNDS[1]
    for w in mem.WITNESS_NAMES:
        estado = mech.conduction_state(mem.conduction_impairment_from_membrane(tope, 0.0, w), w)
        assert estado != "complete_block", (w, estado)
    # y la rampa previa sí satura
    assert mech.potassium_signals(8.0)["hyperkalaemia"] == 1.0
    assert "demasiado suave en el extremo alto" in mem.TWO_READINGS_OF_THE_SAME_QUANTITY["they_disagree_on"] or \
        "extremo alto" in mem.TWO_READINGS_OF_THE_SAME_QUANTITY["they_disagree_on"]


def test_d4_la_membrana_existe_porque_la_rampa_no_tiene_donde_poner_el_calcio():
    razon = mem.TWO_READINGS_OF_THE_SAME_QUANTITY["why_the_membrane_exists_anyway"]
    assert "no tiene umbral que desplazar" in razon


# -- E · esta capa no escribe ni toca nada -------------------------------------------------------------------------

def test_e1_no_escribe_ningun_canal():
    import ast
    from pathlib import Path
    fuente = (Path(__file__).parent / "phase6_mechanisms" / "membrane_excitability.py").read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    construye = [n for n in ast.walk(arbol) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name) and n.func.id == "ChannelDelta"]
    assert construye == []
    # medido por IMPORT, no por mención: la docstring nombra el núcleo justamente para decir que no lo toca
    importados = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            importados.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            importados.add(n.module)
    assert not any(m == "clinical_core" or m.startswith("clinical_core.") for m in importados), importados


def test_e2_no_se_toco_el_nucleo_ni_el_lector():
    import subprocess
    from pathlib import Path
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True,
                            cwd=str(Path(__file__).parent)).stdout
    tocados = [l for l in salida.split() if l]
    for prohibido in ("clinical_core/", "family_parser.py", "active_order_context.py", "family_engine.py",
                      "clinical_cases.py"):
        assert not any(t == prohibido or t.startswith(prohibido) for t in tocados), (prohibido, tocados)
