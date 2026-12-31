"""El calcio actúa sobre el umbral, el potasio sobre el reposo, y lo desconocido no es lo normal.

Punto 3 del mandato del 2026-12-28. SÓLO LECTURA: no escribe canales, no elige magnitudes, no toca `clinical_core/`.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import phase5_families.bradycardia as fam
import phase6_mechanisms.bradycardia as mech
import phase6_mechanisms.membrane_excitability as mem

AQUI = Path(__file__).resolve().parent


# -- A · los tres estados del potasio ------------------------------------------------------------------------------

# == ADAPTADO el 2026-12-31 (`TD-889`): la fuente del potasio, unificada el 2026-12-29 ==============================
#
# `335f022d` (punto 1 del mandato del 2026-12-29, `TD-590`) encontró que `potassium_state` miraba
# `engine.bradycardia.potassium` -- los PARÁMETROS DEL MOTOR -- y por eso llamaba «desconocido» a un potasio que el
# caso sí declara en `investigations.basic_labs.result.potassium_mmol_l`, que es el DATO DEL PACIENTE. No eran dos
# verdades en conflicto: era una fuente mirando al sitio equivocado. Desde esa reparación los CUATRO casos de la
# familia declaran su potasio (4,4 · 4,8 · 4,2 · 7,6) y ninguno queda en `K_UNKNOWN`.
#
# Las cinco pruebas de abajo usaban `bradycardia_ccb_68m` como «el caso sin potasio», que era exactamente la lectura
# defectuosa. La distinción que el mandato del 2026-12-28 exige conservar -- que lo DESCONOCIDO no es lo normal, que
# la vía del potasio no se lee cuando no hay entrada y que no se sustituye por el valor neutro de 4,2 -- **no se
# relaja**: se ejercita sobre la **variante de prueba derivada en memoria** que esa misma reparación dejó hecha
# (`knowledge_state.probe_variant` con `PROBE_WITHHELD`, que cierra `TD-591`), que es material derivado de un caso
# real y no un caso inventado, y que el banco histórico no toca. Es el mismo movimiento que
# `test_bradycardia_core_trajectory.py` ya hizo el 2026-12-29 y que estos cinco no recibieron.
# ==================================================================================================================


def _sin_potasio(case_id: str = "bradycardia_ccb_68m") -> dict:
    """La variante del banco de `case_id` con su potasio RETENIDO, derivada en memoria.

    No modifica el banco, y eso lo comprueba `test_knowledge_state.test_c3` leyéndolo después de cada sonda.
    """
    import clinical_cases as cc
    import phase5_families.knowledge_state as ks
    variante = next(v for v in cc.FAMILIES["bradycardia"]["variants"] if v["id"] == case_id)
    return ks.probe_variant(variante, "potassium_mmol_l", ks.PROBE_WITHHELD)


def _estado_sin_potasio(case_id: str = "bradycardia_ccb_68m") -> dict:
    """`knowledge_state.resolve` sobre la variante retenida: la MISMA resolución única que usa la familia."""
    import phase5_families.bradycardia as fam
    import phase5_families.knowledge_state as ks
    resuelto = ks.resolve(_sin_potasio(case_id), "potassium_mmol_l")
    assert resuelto["usable_by_the_core"] is False, "la variante tiene que dejar la variable sin declarar"
    assert fam.declared_potassium(None) is None, "y sin parámetro de motor que la reponga"
    return resuelto


def _banco_retenido(monkeypatch, case_id: str = "bradycardia_ccb_68m") -> None:
    """Deja el banco EN MEMORIA con el potasio de `case_id` retenido, para que la familia recorra su vía real.

    Es la única forma de ejercitar `K_UNKNOWN` de punta a punta -- `potassium_state` y `conduction_reading` leen el
    banco por identificador -- sin inventar un caso ni parchear la función que se está midiendo. `monkeypatch` lo
    deshace al terminar la prueba, y el archivo del banco no se toca.
    """
    import copy
    import clinical_cases as cc
    familias = copy.deepcopy(dict(cc.FAMILIES))
    familias["bradycardia"] = dict(familias["bradycardia"])
    familias["bradycardia"]["variants"] = [
        (_sin_potasio(case_id) if v["id"] == case_id else v)
        for v in cc.FAMILIES["bradycardia"]["variants"]]
    monkeypatch.setattr(cc, "FAMILIES", familias)


def test_a1_son_tres_estados_y_lo_desconocido_no_es_lo_normal():
    """La distinción que el mandato exige conservar. El nombre mismo lo dice."""
    assert len(mem.K_STATES) == 3
    assert mem.K_UNKNOWN == "UNKNOWN_NOT_A_NORMAL_VALUE"
    assert mem.K_DECLARED != mem.K_UNKNOWN != mem.K_CANDIDATE
    assert "CANDIDATE" in mem.K_CANDIDATE and "NOT_A_NORMAL" in mem.K_UNKNOWN


def test_a2_un_caso_sin_potasio_queda_desconocido_y_no_en_el_valor_neutro():
    """El defecto que el mandato nombra, reparado: antes se sustituía por 4,2.

    ADAPTADO (`TD-889`): los cuatro casos declaran hoy su potasio, así que la mitad «desconocido» se ejercita sobre
    la variante retenida y no sobre un caso al que la lectura defectuosa llamaba desconocido.
    """
    import phase5_families.knowledge_state as ks
    declarados = {"bradycardia_ccb_68m": 4.4, "bradycardia_avb3_78f": 4.8,
                  "bradycardia_bb_54f": 4.2, "bradycardia_hyperk_63m": 7.6}
    for case_id in fam.CASES:
        estado = fam.potassium_state(case_id)
        assert estado["state"] == fam.K_DECLARED, case_id
        assert estado["k_mmol_l"] == pytest.approx(declarados[case_id]), case_id
        assert estado["readable"] is True, case_id
        assert estado["known_to_the_resident"] is False, f"{case_id}: el núcleo lo usa sin revelárselo"
    # Y lo DESCONOCIDO sigue siendo distinto de lo normal, comprobado donde de verdad no hay entrada. El caso del que
    # se deriva declara 4,2, que es EXACTAMENTE el valor neutro: si la capa sustituyera, no se notaría la diferencia,
    # y por eso la sonda se toma de él.
    retenido = _estado_sin_potasio("bradycardia_bb_54f")
    assert fam.potassium_state("bradycardia_bb_54f")["k_mmol_l"] == pytest.approx(fam.NEUTRAL_K_MMOL_L)
    assert retenido["class"] == ks.UNDECLARED
    assert retenido["value"] is None, "no se sustituye por el valor neutro: se queda en None"
    assert retenido["known_to_the_resident"] is False and retenido["usable_by_the_core"] is False


def test_a3_con_el_potasio_desconocido_su_via_no_se_lee(monkeypatch):
    """No se sustituye y no se inventa: la conducción sale sólo de las vías que tienen entrada, y se dice cuál falta.

    ADAPTADO (`TD-889`): con el banco tal como está los cuatro casos declaran potasio, así que la vía SÍ se lee. La
    consecuencia ejecutable de `K_UNKNOWN` -- que es lo que esta prueba protege -- se ejercita sobre el banco con el
    potasio retenido en memoria, recorriendo la misma `conduction_reading` y sin parchearla.
    """
    _banco_retenido(monkeypatch)
    assert fam.potassium_state("bradycardia_ccb_68m")["state"] == fam.K_UNKNOWN
    lectura = fam.conduction_reading("bradycardia_ccb_68m")
    assert lectura["potassium_pathway_not_read"] is True
    assert lectura["potassium_mmol_l"] is None
    assert lectura["membrane"] is None and lectura["membrane_impairment"] is None
    assert lectura["potassium_signals"] is None
    assert "potassium_membrane" not in lectura["pathways_read"]
    assert "pharmacological_blockade" in lectura["pathways_read"]


def test_a4_cada_caso_dice_que_vias_se_leyeron(monkeypatch):
    """ADAPTADO (`TD-889`): desde que los cuatro casos declaran su potasio (`TD-590`), los tres que además tienen una
    causa farmacológica o estructural leen DOS vías y no una. Lo que la prueba afirma -- que cada caso dice qué vías
    se leyeron, y que la del potasio sólo aparece donde hay potasio -- se comprueba igual, y la segunda mitad añade
    lo que antes era la única lectura: con el potasio retenido, la vía del potasio desaparece de la lista.
    """
    esperado = {
        "bradycardia_ccb_68m": ("pharmacological_blockade", "potassium_membrane"),
        "bradycardia_bb_54f": ("pharmacological_blockade", "potassium_membrane"),
        "bradycardia_avb3_78f": ("structural_block", "potassium_membrane"),
        "bradycardia_hyperk_63m": ("potassium_membrane",),
    }
    for case_id, vias in esperado.items():
        assert sorted(fam.conduction_reading(case_id)["pathways_read"]) == sorted(vias), case_id
    _banco_retenido(monkeypatch)
    assert fam.conduction_reading("bradycardia_ccb_68m")["pathways_read"] == ("pharmacological_blockade",)


def test_a5_el_estado_desconocido_dice_que_lo_haria_legible(monkeypatch):
    """ADAPTADO (`TD-889`): sobre el banco de hoy este caso declara su potasio, así que no hay estado desconocido que
    leer. La frase que la prueba exige se comprueba donde ese estado existe: con el potasio retenido."""
    _banco_retenido(monkeypatch)
    estado = fam.potassium_state("bradycardia_ccb_68m")
    assert estado["state"] == fam.K_UNKNOWN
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
    import test_phase6_transition_analysis as tr
    tocados = [l for l in salida.split() if l]
    # Ver `test_phase6_transition_analysis.undeclared_edits`: del núcleo sólo puede tocarse lo que la etapa ACTIVA del
    # linaje declara —sus archivos y las inserciones de su reversión—, porque abrir una enmienda lo edita por el único
    # camino que el linaje admite. El lector, el motor heredado y el banco siguen prohibidos sin excepción, y un
    # archivo del núcleo editado fuera de esa declaración pone esta guarda roja igual que antes. **La membrana sigue
    # sin promoverse: esta capa no tocó el núcleo, y lo que lo tocó fue la Enmienda 6 del bloqueo estructural.**
    assert tr.undeclared_edits(tocados, forbidden=("family_parser.py", "active_order_context.py",
                                                  "family_engine.py", "clinical_cases.py")) == [], tocados
    assert "clinical_core/membrane_excitability.py" not in tocados, "la membrana no entró al núcleo"


# -- G · qué es, exactamente, la variable que pasa de 0,315 a 0,000 ------------------------------------------------
# Mandato del 2026-12-28, punto 4: había que contestarlo ANTES de promoverla.

def test_g1_la_variable_esta_declarada_como_deterioro_instantaneo_y_no_como_las_otras_tres():
    """El mandato ofrecía cuatro lecturas. La respuesta es una, y las otras tres se niegan por su nombre."""
    significado = mem.conduction_variable_meaning()
    assert significado["name"] == "conduction_impairment"
    assert "DÉFICIT INSTANTÁNEO" in significado["quantity"]
    assert "no es una historia" in significado["quantity"] or "no una historia" in significado["quantity"]
    for negada in ("recuperación", "deterioro acumulado", "carga de bloqueo", "el estado del paciente"):
        assert negada in significado["it_is_not"], negada
        assert len(significado["it_is_not"][negada]) > 30, negada


def test_g2_no_acumula_nada_y_se_comprueba_que_no_tiene_memoria():
    """«no acumula nada»: el mismo minuto da el mismo valor se haya llegado a él como se haya llegado."""
    directo = mem.conduction_impairment_from_membrane(7.6, mem.calcium_effect_at(5, 40))
    # el minuto 40 calculado desde cero y el minuto 40 tras recorrer todos los anteriores dan lo mismo
    for minuto in range(1, 40):
        mem.conduction_impairment_from_membrane(7.6, mem.calcium_effect_at(5, minuto))
    assert mem.conduction_impairment_from_membrane(7.6, mem.calcium_effect_at(5, 40)) == directo


def test_g3_el_retorno_a_0_315_es_la_misma_cuenta_con_el_calcio_en_cero():
    """No es una recaída modelada: es el mismo número que sin calcio."""
    sin_calcio = mem.conduction_impairment_from_membrane(7.6, 0.0)
    agotado = mem.conduction_impairment_from_membrane(7.6, mem.calcium_effect_at(5, 40))
    assert agotado == sin_calcio == pytest.approx(0.315, abs=5e-4)
    assert "MISMA cuenta" in mem.conduction_variable_meaning()["why_it_returns_to_0_315_at_minute_40"]


def test_g4_el_par_que_hay_que_leer_junto_existe_y_dice_cosas_distintas():
    """Con calcio pleno sobre potasio alto: conducción restablecida Y sustrato sin corregir."""
    con = mem.excitability_gap(7.6, calcium_effect=1.0)
    assert mem.conduction_impairment_from_membrane(7.6, 1.0) == 0.0, "la conducción no está deteriorada"
    assert con["resting_deviation_mv"] == pytest.approx(6.3, abs=1e-6), "y el sustrato sigue a 6,3 mV de lo normal"
    assert con["substrate_is_corrected"] is False
    # el calcio NO mueve el sustrato: es la comprobación de que son dos cantidades y no una
    sin = mem.excitability_gap(7.6, calcium_effect=0.0)
    assert con["resting_deviation_mv"] == sin["resting_deviation_mv"]
    assert "lectura peligrosa" in mem.conduction_variable_meaning()["the_pair_that_must_be_read_together"]


def test_g5_un_potasio_normal_tiene_el_sustrato_corregido():
    """El control del otro lado: si la desviación no fuera cero en lo normal, no mediría lo que dice medir."""
    normal = mem.excitability_gap(4.2)
    assert normal["resting_deviation_mv"] == 0.0
    assert normal["substrate_is_corrected"] is True


# -- H · la distancia no pasa de la de referencia -----------------------------------------------------------------

def test_h1_el_calcio_no_crea_una_conduccion_mejor_que_la_normal():
    """Sin el tope salía 20,7 mV contra 20,0 de referencia, y 20,7 dice algo que no ocurre."""
    con = mem.excitability_gap(7.6, calcium_effect=1.0)
    assert con["gap_mv"] == mem.REFERENCE_GAP_MV
    assert con["gap_mv_uncapped"] == pytest.approx(20.7, abs=1e-6)
    assert con["gap_was_capped"] is True


def test_h2_el_tope_no_cambia_NINGUN_deterioro_en_todo_el_rango():
    """836 pares (potasio, calcio): el tope cambia la distancia informada y 0 deterioros. No es una recalibración."""
    topadas = cambiados = 0
    for ki in range(15, 91):
        k = ki / 10
        for ci in range(0, 11):
            ca = ci / 10
            lectura = mem.excitability_gap(k, calcium_effect=ca)
            if lectura["gap_was_capped"]:
                topadas += 1
            con_tope = mem.conduction_impairment_from_membrane(k, ca)
            sin_tope = max(0.0, min(1.0, 1.0 - lectura["gap_mv_uncapped"] / mem.REFERENCE_GAP_MV))
            if abs(con_tope - sin_tope) > 1e-9:
                cambiados += 1
    assert topadas == 532, topadas
    assert cambiados == 0, f"el tope cambió {cambiados} deterioros: ya no es sólo una lectura honesta"


def test_h3_el_tope_no_introduce_ninguna_magnitud_nueva():
    """Reutiliza `REFERENCE_GAP_MV`, que ya estaba declarada antes de este cambio."""
    fuente = (AQUI / "phase6_mechanisms" / "membrane_excitability.py").read_text(encoding="utf-8")
    assert "distancia = min(sin_topar, REFERENCE_GAP_MV)" in fuente
    assert "no se introduce ninguna magnitud nueva" in fuente
    # y el valor sin topar se conserva, para que el tope sea visible y no silencioso
    assert "gap_mv_uncapped" in fuente


def test_h4_la_familia_expone_el_par_y_no_solo_el_cero():
    """Un 0,000 solo es la lectura peligrosa: la familia tiene que entregar las dos cantidades."""
    import phase5_families.bradycardia as fam
    con_calcio = fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=7)
    assert con_calcio["conduction_impairment"] == 0.0
    assert con_calcio["substrate_deviation_mv"] == pytest.approx(6.3, abs=1e-6)
    assert con_calcio["substrate_is_corrected"] is False
    assert con_calcio["conduction_restored_but_substrate_not_corrected"] is True
    # y cuando el calcio se agota, el par vuelve a decir que la conducción también está deteriorada
    agotado = fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=40)
    assert agotado["conduction_restored_but_substrate_not_corrected"] is False
    assert agotado["conduction_impairment"] == pytest.approx(0.315, abs=5e-4)


def test_h5_un_caso_sin_potasio_no_inventa_un_sustrato(monkeypatch):
    """La distinción del punto 3 se conserva: desconocido no es normal, tampoco para el sustrato.

    ADAPTADO (`TD-889`): mismo motivo y mismo remedio que `test_a3`, sobre la variante retenida.
    """
    import phase5_families.bradycardia as fam
    _banco_retenido(monkeypatch)
    lectura = fam.conduction_reading("bradycardia_ccb_68m", minute=4)
    assert lectura["potassium_pathway_not_read"] is True
    assert lectura["substrate_deviation_mv"] is None
    assert lectura["substrate_is_corrected"] is None
    assert lectura["conduction_restored_but_substrate_not_corrected"] is False
