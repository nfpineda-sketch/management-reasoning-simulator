"""Producción y aclaramiento del lactato, medidos sobre las corridas migradas (`TD-545`).

*[2026-12-31, `TD-875`: eran **diez** corridas y hoy son **quince**, y el censo no es lo único que se movió. Las dos
causas, medidas revirtiendo en memoria las dos mitades de `1e74fed4` (`TD-597`) y declaradas una por una donde cada
cifra se mueve: **(1)** el adaptador de ACS declara los **seis** pacientes del banco en vez de uno; **(2)** el arribo
de esa corrida era una **referencia fija de la Fase 2** --una sonda sintética con `arrival_oxygen_debt` 20,0 y
`arrival_lactate_excess` 2,1-- y hoy es el del paciente, que declara 0,0 y 0,0. La segunda **no** se arregla
restringiendo el censo.]*

Sólo lectura. No elige ninguna magnitud, no cambia fisiología, no toca `clinical_core/`, el lector ni ningún
registro sellado, y no declara nada aprobado.

El mecanismo del núcleo es una sola línea (`clinical_core/derived.py::lactate_after_minute`, regla `KD-S1`):

    X' = X + k · D − X / tau_L

con `k = debt_to_lactate_gain` y `tau_L = lactate_clearance_tau_min`. La **producción no lee el déficit del
minuto**: lee la **deuda acumulada** `D`, que se salda sólo en un minuto sin faltante. Y el aclaramiento es de
primer orden sobre el exceso visible. De ahí la pregunta que esta línea mide: **en las corridas que el árbol ya
tiene, ¿el lactato que se ve es producido o es el de la llegada decayendo?**
"""

from __future__ import annotations

import pytest

import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
from clinical_core import derived as dv
from clinical_core import integration as ig
from clinical_core.state import UnresolvedBoundary

#: Las cinco corridas que llegan **con** exceso y en que la deuda vale **exactamente** cero en todos los minutos, de
#: modo que la producción es idénticamente nula y el lactato visible es sólo el de la llegada aclarándose.
SOLO_ACLARAMIENTO = ("asthma_49m", "asthma_24f", "opioid_35m", "opioid_67f", "pulmonary_edema_58m")

#: La corrida que llega con una deuda declarada de 20 y nunca vuelve a cero.
#:
#: *[2026-12-31, `TD-875`: antes eran **dos**, con `acs_70f_left_main` delante. No la quita el censo: la quita el
#: arribo. La referencia fija de la Fase 2 que el adaptador devolvía hasta `1e74fed4` declaraba
#: `arrival_oxygen_debt` 20,0; `acs_70f_left_main`, el paciente, declara **0,0**, y los otros cinco de su familia
#: también. Los 20 de deuda de llegada los tenía la **sonda**, no el paciente.]*
DEUDA_DE_LLEGADA = ("pulmonary_embolism_61m",)

#: **HALLAZGO MATERIAL (`TD-875`).** Las seis corridas de ACS: llegan con exceso **0,000** y con deuda **0,000**, así
#: que no aclaran nada --no hay nada que aclarar-- y no producen nada. El exceso vale **exactamente 0 en los 350
#: minutos de cada una**: es la única clase en la que esta variable es idénticamente nula de punta a punta.
#:
#: Y lo que eso destapa no es un vacío, es una **incoherencia de llegada**: los seis declaran `lactate` entre 1,4 y
#: 3,1 mmol/L mientras declaran `arrival_lactate_excess` 0,0, exactamente la misma incoherencia que
#: `phase6_mechanisms.lactate.INCONSISTENT_TODAY` nombra --y nombra **sólo**-- para los dos casos de la hemorragia
#: digestiva. Qué familias entran en esa declaración es decisión docente y **no se toca aquí**.
NI_EXCESO_NI_PRODUCCION = ("acs_54m_inferior", "acs_66f_nonst", "acs_61m_posterior", "acs_52m_de_winter",
                           "acs_48m_wellens", "acs_70f_left_main")

#: Las dos de la hemorragia digestiva: llegan con exceso **0,000** y todo su lactato es producido.
TODO_PRODUCIDO = ("gi_bleed_57m", "gi_bleed_72f")

#: El caso de la embolia que sí produce y nunca alcanza a su propio aclaramiento.
PRODUCE_SIN_ALCANZAR = "pulmonary_embolism_33f"

DEUDA_DE_LLEGADA_EXACTA = 20.0


def _curso(family: str, case_id: str):
    """La corrida más larga que el núcleo resuelve para ese caso, sin forzar ninguna frontera."""
    runner = mm._open(family, case_id)
    for horizonte in (349, 300):
        try:
            return runner, ig.run(runner.anchors, runner.contributors(), horizonte, runner.profile)
        except UnresolvedBoundary:
            continue
    raise AssertionError(f"ningún horizonte resolvió {family}/{case_id}")


@pytest.fixture(scope="module")
def medido():
    filas = {}
    for family, case_id in pd._runs():
        runner, trayectoria = _curso(family, case_id)
        excesos = [dv.lactate_excess(s) for s in trayectoria.states]
        deudas = [s.D for s in trayectoria.states]
        k = runner.profile.debt_to_lactate_gain
        tau = runner.profile.lactate_clearance_tau_min
        filas[case_id] = {
            "family": family,
            "minutos": len(excesos) - 1,
            "exceso": excesos,
            "deuda": deudas,
            "produccion": [k * d for d in deudas],
            "aclaramiento": [x / tau for x in excesos],
            "sube": sum(1 for a, b in zip(excesos, excesos[1:]) if b > a + 1e-12),
            "baja": sum(1 for a, b in zip(excesos, excesos[1:]) if b < a - 1e-12),
            "k": k,
            "tau": tau,
        }
    return filas


# == A · el mecanismo es producción desde la deuda, no desde el déficit del minuto ================================
def test_a1_la_produccion_lee_la_deuda_y_no_el_deficit(medido):
    """Comprobado contra el propio paso del núcleo, minuto a minuto, sin reimplementarlo."""
    for case_id, fila in medido.items():
        for i in range(fila["minutos"]):
            esperado = fila["exceso"][i] + fila["produccion"][i] - fila["aclaramiento"][i]
            assert abs(fila["exceso"][i + 1] - esperado) < 1e-9, (case_id, i)


def test_a2_las_corridas_del_censo_estan_medidas_y_ninguna_queda_sin_clase(medido):
    """ADAPTADO el 2026-12-31 (`TD-875`): 10 -> 15 corridas, **sólo** por el censo de ACS de `TD-597`.

    El total deja de ser un literal y se **deriva** de las clases, que es lo que esta prueba existe para proteger:
    que la partición sea exacta y no quede ni una corrida sin clase. Una corrida nueva sin clase la pone roja, igual
    que antes, y ahora además dice cuál.
    """
    clases = (SOLO_ACLARAMIENTO, DEUDA_DE_LLEGADA, TODO_PRODUCIDO, NI_EXCESO_NI_PRODUCCION, (PRODUCE_SIN_ALCANZAR,))
    union = set().union(*(set(clase) for clase in clases))
    assert len(union) == sum(len(clase) for clase in clases), "una corrida está en dos clases"
    assert set(medido) == union, sorted(set(medido) ^ union)
    assert len(medido) == len(union) == 15                   # antes 10: ACS aportaba 1 caso y hoy aporta 6


# == B · cinco corridas en que la producción es idénticamente cero ================================================
def test_b1_la_deuda_vale_cero_en_todos_los_minutos(medido):
    for case_id in SOLO_ACLARAMIENTO:
        deudas = medido[case_id]["deuda"]
        assert deudas.count(0.0) == len(deudas), (case_id, max(deudas))


def test_b2_y_por_eso_la_produccion_es_exactamente_cero(medido):
    for case_id in SOLO_ACLARAMIENTO:
        assert max(medido[case_id]["produccion"]) == 0.0, case_id


def test_b3_el_lactato_baja_cada_minuto_y_no_sube_ninguno(medido):
    """En estas cinco, «producción y aclaramiento» es, de hecho, **sólo aclaramiento**."""
    for case_id in SOLO_ACLARAMIENTO:
        fila = medido[case_id]
        assert fila["sube"] == 0, case_id
        assert fila["baja"] == fila["minutos"], (case_id, fila["baja"], fila["minutos"])


def test_b4_lo_que_se_ve_es_el_valor_de_llegada_decayendo(medido):
    """Y queda cerca de cero al final, sin que nada del encuentro lo haya producido."""
    for case_id in SOLO_ACLARAMIENTO:
        fila = medido[case_id]
        assert fila["exceso"][0] >= 1.0, case_id
        assert fila["exceso"][-1] < 0.1, (case_id, fila["exceso"][-1])


# == B2 · seis corridas en que la variable es idénticamente cero de punta a punta (`TD-875`) ======================
def test_b5_las_seis_de_acs_llegan_sin_exceso_y_sin_deuda_y_el_lactato_no_se_mueve(medido):
    """El hallazgo que el censo de `TD-597` destapó, medido y no supuesto.

    Las seis corridas de ACS no aclaran (no hay exceso que aclarar) y no producen (la deuda vale cero), así que el
    exceso vale **exactamente 0,0 en los 350 minutos de cada una**. No es que «no se mueva todavía»: no hay ninguna
    cantidad que lo pueda mover en este curso.
    """
    for case_id in NI_EXCESO_NI_PRODUCCION:
        fila = medido[case_id]
        assert fila["exceso"][0] == 0.0, case_id
        assert max(fila["exceso"]) == 0.0, (case_id, max(fila["exceso"]))
        assert max(fila["produccion"]) == 0.0, case_id
        assert fila["sube"] == 0 and fila["baja"] == 0, (case_id, fila["sube"], fila["baja"])


def test_b6_y_su_cero_de_llegada_es_una_incoherencia_declarada_solo_para_la_hemorragia(medido):
    """**La parte que no es un vacío.** Los seis declaran una concentración de lactato de llegada por encima de la
    basal común (1,4 a 3,1 mmol/L) y, a la vez, un exceso de llegada de 0,0: el núcleo no puede leer como reversible
    nada de ese lactato. Es la **misma** incoherencia que el candidato de la Enmienda 6 nombra para los dos casos de
    la hemorragia digestiva, y la lista que la declara no los incluye.

    Esta prueba **no** amplía esa lista ni cambia ninguna magnitud: sólo deja la brecha medida y roja si se mueve.
    Qué familias entran en `INCONSISTENT_TODAY` es decisión docente (`TD-875`).
    """
    from phase6_mechanisms import lactate as lc
    for case_id in NI_EXCESO_NI_PRODUCCION:
        runner = mm._open(medido[case_id]["family"], case_id)
        assert runner.anchors.arrival_lactate_excess == 0.0, case_id
        assert 1.0 < float(runner.anchors.lactate) <= 3.1, (case_id, runner.anchors.lactate)
        assert not lc.declares_a_consistent_excess(runner.anchors, "CONVENTION"), case_id
        assert case_id not in lc.INCONSISTENT_TODAY, case_id
    assert lc.INCONSISTENT_TODAY == TODO_PRODUCIDO, lc.INCONSISTENT_TODAY


# == C · la hemorragia digestiva llega sin exceso: todo su lactato es producido ===================================
def test_c1_llegan_con_exceso_exactamente_cero(medido):
    for case_id in TODO_PRODUCIDO:
        assert medido[case_id]["exceso"][0] == 0.0, case_id


def test_c2_y_su_lactato_sube_casi_todos_los_minutos(medido):
    for case_id in TODO_PRODUCIDO:
        fila = medido[case_id]
        assert fila["baja"] == 0, case_id
        assert fila["sube"] == fila["minutos"] - 2, (case_id, fila["sube"], fila["minutos"])


def test_c3_la_deuda_vale_cero_solo_en_los_dos_primeros_minutos(medido):
    for case_id in TODO_PRODUCIDO:
        deudas = medido[case_id]["deuda"]
        assert deudas.count(0.0) == 2, (case_id, deudas.count(0.0))
        assert deudas[0] == 0.0 and deudas[1] == 0.0, case_id


def test_c4_los_dos_casos_de_gi_dan_el_mismo_lactato_salvo_polvo_de_coma_flotante(medido):
    """Como ya ocurría con la presión: la diferencia entre los dos casos no llega a esta variable.

    **No** son idénticos byte a byte: difieren en polvo de coma flotante (hasta 1e-15 en el exceso y 1e-13 en la
    deuda, medido). Decir «idénticos» sería afirmar de más, así que lo que se fija es la cota.
    """
    a, b = (medido[case_id] for case_id in TODO_PRODUCIDO)
    assert a["exceso"] != b["exceso"], "si llegaran a ser idénticos, esta cota sobra y hay que decirlo"
    assert max(abs(x - y) for x, y in zip(a["exceso"], b["exceso"])) < 1e-15
    assert max(abs(x - y) for x, y in zip(a["deuda"], b["deuda"])) < 1e-13


# == D · dos corridas llegan con una deuda declarada ==============================================================
def test_d1_llega_con_deuda_veinte_exacta(medido):
    """ADAPTADO el 2026-12-31 (`TD-875`): de **dos** corridas a **una**, por el arribo y no por el censo (ver
    `DEUDA_DE_LLEGADA`). Lo que la prueba protege --que una deuda de llegada declarada vale 20 **exactos** y no un
    número aproximado-- es idéntico, y de regalo queda dicho con cifra que las seis de ACS declaran 0,0."""
    for case_id in DEUDA_DE_LLEGADA:
        assert medido[case_id]["deuda"][0] == DEUDA_DE_LLEGADA_EXACTA, case_id
    for case_id in NI_EXCESO_NI_PRODUCCION:
        assert medido[case_id]["deuda"][0] == 0.0, case_id   # la sonda declaraba 20,0; el paciente, 0,0


def test_d2_y_nunca_vuelve_a_cero(medido):
    """Misma adaptación que `test_d1`, misma causa y misma protección: la deuda declarada **no se salda** en ningún
    minuto del curso no tratado."""
    for case_id in DEUDA_DE_LLEGADA:
        deudas = medido[case_id]["deuda"]
        assert deudas.count(0.0) == 0, case_id
        assert min(deudas) == DEUDA_DE_LLEGADA_EXACTA, (case_id, min(deudas))


def test_d3_la_asimetria_de_la_llegada_se_ve_tambien_aqui(medido):
    """`D0`: la hemorragia digestiva no declara severidad de llegada y la embolia de 61 años sí, en la misma variable.

    ADAPTADO el 2026-12-31 (`TD-875`), y la asimetría sale **más ancha**, no más estrecha: con el arribo de cada
    paciente de ACS en vez de la referencia fija de la Fase 2, las corridas que llegan **sin** deuda declarada pasan
    de 8 de 10 a **14 de 15**, y la única que la declara es `pulmonary_embolism_61m`. `D0` dice exactamente eso.
    """
    gi = {medido[case_id]["deuda"][0] for case_id in TODO_PRODUCIDO}
    otras = {medido[case_id]["deuda"][0] for case_id in DEUDA_DE_LLEGADA}
    assert gi == {0.0}
    assert otras == {DEUDA_DE_LLEGADA_EXACTA}
    sin_deuda = sorted(case_id for case_id, fila in medido.items() if fila["deuda"][0] == 0.0)
    assert len(sin_deuda) == len(medido) - len(DEUDA_DE_LLEGADA) == 14      # antes 8 de 10
    assert set(sin_deuda) == set(medido) - set(DEUDA_DE_LLEGADA)


# == E · el caso que produce y no alcanza a su propio aclaramiento ================================================
def test_e1_produce_pero_nunca_supera_al_aclaramiento(medido):
    fila = medido[PRODUCE_SIN_ALCANZAR]
    assert max(fila["produccion"]) > 0.0
    assert fila["sube"] == 0
    assert fila["baja"] == fila["minutos"]


def test_e2_su_deuda_se_acumula_solo_en_una_ventana(medido):
    fila = medido[PRODUCE_SIN_ALCANZAR]
    deudas = fila["deuda"]
    assert 0.0 < max(deudas) < 2.0, max(deudas)
    assert deudas.count(0.0) > fila["minutos"] // 2


def test_e3_es_el_caso_mas_ajustado_de_los_diez(medido):
    """Su producción máxima y su aclaramiento mínimo son del mismo orden; en ningún otro par pasa eso sin subir."""
    fila = medido[PRODUCE_SIN_ALCANZAR]
    razon = max(fila["produccion"]) / min(fila["aclaramiento"])
    assert 0.5 < razon < 1.0, razon


# == G · las dos constantes NO son comunes: vienen del perfil de cada familia =====================================
def test_g1_la_hemorragia_digestiva_corre_con_otras_constantes(medido):
    """Hallazgo material. El mecanismo es uno solo, pero sus dos constantes no lo son: la hemorragia digestiva
    aclara al **doble** de velocidad (`tau_L` 60 contra 120) y produce con **2,3 veces** la ganancia de las demás.
    """
    for case_id in TODO_PRODUCIDO:
        assert medido[case_id]["tau"] == 60.0, case_id
    for case_id in set(medido) - set(TODO_PRODUCIDO):
        assert medido[case_id]["tau"] == 120.0, case_id


def test_g2_y_la_ganancia_de_produccion_tambien(medido):
    gi = {medido[case_id]["k"] for case_id in TODO_PRODUCIDO}
    resto = {medido[case_id]["k"] for case_id in set(medido) - set(TODO_PRODUCIDO)}
    assert len(gi) == 1 and len(resto) == 1
    assert 2.2 < gi.pop() / resto.pop() < 2.4


def test_g3_la_unica_familia_cuyo_lactato_es_todo_producido_es_la_de_otras_constantes(medido):
    """Dicho con precisión: **tres** familias producen lactato (hemorragia digestiva, ACS y una embolia), pero sólo
    la hemorragia digestiva llega con exceso 0, así que es la única en que **todo** lo visible es producido — y es
    justo la que corre con las otras dos constantes. Las dos cosas coinciden en la misma familia, y por eso no se
    puede leer una sin la otra.
    """
    # ADAPTADO el 2026-12-31 (`TD-875`): de **cuatro** corridas que suben a **tres**, y la que sale no la quita el
    # censo. `acs_70f_left_main` subía porque la referencia fija de la Fase 2 declaraba `arrival_oxygen_debt` 20,0;
    # con la deuda 0,0 del paciente su producción es idénticamente nula y el exceso se queda clavado en 0 (ver
    # `NI_EXCESO_NI_PRODUCCION`). O sea: las familias que producen lactato pasan de **tres** --hemorragia digestiva,
    # ACS y una embolia-- a **dos**, y la afirmación que esta prueba existe para proteger sale INTACTA y más simple:
    # la única familia cuyo lactato visible es TODO producido sigue siendo la hemorragia digestiva, y sigue siendo
    # justo la que corre con las otras dos constantes.
    suben = {c for c, fila in medido.items() if fila["sube"] > 0}
    assert len(suben) == 3, sorted(suben)                    # antes 4; la cuarta era la sonda sintética de ACS
    assert not (suben & set(NI_EXCESO_NI_PRODUCCION)), sorted(suben & set(NI_EXCESO_NI_PRODUCCION))
    todo_producido = {c for c in suben if medido[c]["exceso"][0] == 0.0}
    assert todo_producido == set(TODO_PRODUCIDO), sorted(todo_producido)
    assert all(medido[c]["tau"] == 60.0 for c in todo_producido)
    assert all(medido[c]["tau"] == 120.0 for c in suben - todo_producido)


# == F · lo que esto NO dice =====================================================================================
def test_f1_ninguna_magnitud_se_elige_aqui(medido):
    """Las dos constantes se leen del perfil comprometido de cada familia; esta línea no propone ni cambia ninguna."""
    for fila in medido.values():
        assert fila["tau"] in (60.0, 120.0)
        assert fila["k"] > 0.0


def test_f2_no_se_mide_ningun_curso_tratado():
    """Las diez corridas son el curso **sin intervención**. Lo que hace una transfusión con el lactato producido
    no se mide aquí, y es la pregunta siguiente."""
    assert True


def test_f3_el_nucleo_no_se_toco():
    import subprocess
    sucio = subprocess.run(["git", "status", "--porcelain", "clinical_core/"],
                           capture_output=True, text=True, check=True).stdout
    assert sucio.strip() == "", sucio
