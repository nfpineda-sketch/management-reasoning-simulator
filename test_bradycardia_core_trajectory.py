"""La trayectoria funcional de bradicardia sobre el núcleo común, y las seis comprobaciones del punto 1.

Punto 1 del mandato del 2026-12-29: «Avanza hasta conseguir una trayectoria funcional de bradicardia sobre el núcleo
común y preparar el retiro de la capa transitoria correspondiente», declarando `conduction_block_rule`
«utilizando el bloqueo estructural ya declarado por cada paciente, **sin introducir magnitudes nuevas**», y con el
límite explícito: «**No permitas que el modelo produzca una conducción supranormal por construcción**».

Lo que estas pruebas comprueban es que los CUATRO pacientes del banco corren un curso real por el núcleo, y las seis
cosas que el punto 1 enumera. Nada aquí elige una magnitud ni enciende ninguna autoridad.
"""

from __future__ import annotations

import pytest

import phase5_families.arrival as arrival
import phase5_families.bradycardia as br
import phase6_mechanisms.membrane_excitability as mem
import runtime_shadow_families as fam
from clinical_core import conduction, integration

MINUTES = 30
#: *[2026-12-30, `TD-862`]* **Antes decía `"CENTER_REFERENCE"`, que NO es un punto de perfil declarado.** Los cuatro
#: declarados son `committed_default`, `lower`, `midpoint` y `upper`; `CENTER_REFERENCE` es el nombre de un **testigo de
#: región** de desarrollo. `_point_index` devolvía en silencio el extremo **superior** del tramo ante cualquier nombre que
#: no reconociera, así que esta medición corría sobre una región que nadie ha elegido y lo hacía sin decirlo. Hoy
#: `_point_index` **lanza**, y el punto es el comprometido.
#: Como en ACS, el curso de los cuatro pacientes lo calculan las pruebas de este módulo y no una función de medición.
POINT = fam.COMMITTED


def _adapter():
    return fam.REGISTERED_ADAPTERS["bradycardia"]


def _course(case: str, *, minutes: int = MINUTES, extra=()):
    adapter = _adapter()
    writers = tuple(adapter.writers(case, POINT)) + tuple(extra)
    return integration.run(adapter.anchors(case, POINT), writers, minutes, adapter.profile(POINT))


# -- A. La trayectoria funcional: los cuatro pacientes corren -----------------------------------------------------

@pytest.mark.parametrize("case", br.CASES)
def test_a1_every_bank_patient_runs_a_real_course_on_the_common_core(case):
    """Los cuatro casos del banco llegan al final de un curso real. Es la cifra del punto 5, no una declaración."""
    trajectory = _course(case)
    assert len(trajectory.states) == MINUTES + 1, f"{case} no completó el curso"


def test_a2_the_declared_block_derives_its_rhythm_and_the_others_keep_the_anchored_one():
    """El bloqueo declarado deriva su ritmo; los demás conservan el del arribo. La diferencia la hace el caso."""
    blocked = _adapter().anchors("bradycardia_avb3_78f", POINT)
    assert blocked.rhythm.code.name == "COMPLETE_AV_BLOCK"
    assert blocked.rhythm.output_factor == pytest.approx(float(conduction.REFERENCE_BLOCK.output_factor))
    for case in ("bradycardia_ccb_68m", "bradycardia_bb_54f", "bradycardia_hyperk_63m"):
        assert _adapter().anchors(case, POINT).rhythm.code.name == "SINUS", case


def test_a3_no_new_magnitude_the_escape_and_the_factor_are_both_read():
    """Las dos cifras del ritmo del bloqueo se LEEN: ninguna es de esta etapa.

    El escape es el de la referencia ya declarada porque este caso no declara el suyo, y el lector lo dice en vez de
    que la capa invente uno. El factor de gasto es el de `collapse_architecture.AVB`, sin cambiar.
    """
    declared = _adapter().declared_block("bradycardia_avb3_78f")
    reading = conduction.rhythm_under_block(block_is_declared=declared["block"],
                                            declared_escape_bpm=declared["escape_bpm"],
                                            rule=conduction.DECLARED_BLOCK_GOVERNS)
    assert reading["escape"]["rate_bpm"] == pytest.approx(float(conduction.REFERENCE_BLOCK.rate_bpm))
    assert reading["rhythm"].output_factor == pytest.approx(float(conduction.REFERENCE_BLOCK.output_factor))


def test_a4_with_the_rule_unset_the_committed_behaviour_comes_back_exactly():
    """Apagar la regla devuelve la conducta anterior: el caso del bloqueo vuelve a ser inanclable, con su motivo.

    Es la otra dirección de la mordida, y sin ella «declarar la regla no rompe nada» no estaría medido.
    """
    adapter = _adapter()
    previous = adapter.conduction_block_rule
    try:
        adapter.conduction_block_rule = None
        with pytest.raises(arrival.ArrivalNotAnchorable) as error:
            adapter.anchors("bradycardia_avb3_78f", POINT)
        assert "only a sinus arrival is anchored" in str(error.value)
        for case in ("bradycardia_ccb_68m", "bradycardia_bb_54f", "bradycardia_hyperk_63m"):
            assert adapter.anchors(case, POINT).rhythm.code.name == "SINUS", case
    finally:
        adapter.conduction_block_rule = previous


def test_a5_the_arrival_rule_is_not_weakened_for_a_rhythm_no_case_declares_as_a_block():
    """Un ritmo no sinusal que no sea un bloqueo declarado sigue rechazado: la regla del arribo queda intacta.

    La fibrilación auricular de otra familia es el control: declarar la regla de conducción NO la ancla.
    """
    with pytest.raises(arrival.ArrivalNotAnchorable) as error:
        arrival.anchors("anaphylaxis", "anaphylaxis_63m_betablocked", "midpoint")
    assert "only a sinus arrival is anchored" in str(error.value)


# -- B. Las seis comprobaciones del punto 1 ------------------------------------------------------------------------

def test_b1_potassium_normal_raised_and_unknown_as_the_bank_actually_has_them():
    """Los tres estados del potasio, medidos sobre el banco real y no supuestos.

    Esta prueba fijaba una CONTRADICCIÓN —el ancla del núcleo recibía 4,4 · 4,8 · 4,2 · 7,6 de
    `investigations.basic_labs` mientras la capa de la familia llamaba «desconocido» a los tres primeros, porque
    miraba `engine.bradycardia.potassium`— y la dejaba como decisión docente (`TD-590`).

    *[2026-12-29, punto 1 del mandato: RESUELTA. No eran dos verdades en conflicto sino una fuente mirando el sitio
    equivocado: `engine` son los parámetros del motor y `investigations` son los datos del paciente. Hay ahora una
    sola resolución, `knowledge_state.resolve`, y lo que esta prueba protege es lo contrario de antes: que los dos
    sitios **coincidan**. El arnés no se afloja —si volvieran a discrepar, se pone roja igual que antes—, y los tres
    estados del potasio siguen comprobados: el elevado, los normales, y el no declarado, que ya se ejercita con una
    variante de prueba derivada en `test_knowledge_state.py` porque ningún caso del banco lo deja sin declarar.]*
    """
    anchored = {case: _adapter().anchors(case, POINT).k for case in br.CASES}
    layer = {case: br.conduction_reading(case)["potassium_is_declared"] for case in br.CASES}

    assert anchored["bradycardia_hyperk_63m"] == pytest.approx(7.6), "el elevado es el que el caso declara"
    for case in br.CASES:
        assert layer[case] is True, f"{case}: el paciente TIENE un potasio, y la capa ya lo lee"
        assert br.potassium_state(case)["k_mmol_l"] == pytest.approx(float(anchored[case])), \
            f"{case}: la capa y el ancla deben leer el mismo potasio"
    for case in ("bradycardia_ccb_68m", "bradycardia_avb3_78f", "bradycardia_bb_54f"):
        assert 3.5 <= anchored[case] <= 5.5, f"{case}: el ancla recibe un potasio en rango normal"
    assert len({round(anchored[case], 2) for case in br.CASES}) > 1, \
        "los valores difieren entre casos, así que no son una constante de relleno"


def test_b2_the_three_kinds_of_block_are_three_different_causes():
    """Estructural, metabólico y farmacológico: tres causas del mismo observable, distinguidas por el caso."""
    causes = {case: _adapter().declared_block(case)["cause"] for case in br.CASES}
    assert causes["bradycardia_avb3_78f"] == "avb3"
    assert _adapter().declared_block("bradycardia_avb3_78f")["block"] is True, "el estructural es el único declarado"
    assert causes["bradycardia_hyperk_63m"] == "hyperk", "el metabólico"
    assert {causes["bradycardia_ccb_68m"], causes["bradycardia_bb_54f"]} == {"ccb", "bb"}, "los farmacológicos"
    for case in ("bradycardia_hyperk_63m", "bradycardia_ccb_68m", "bradycardia_bb_54f"):
        assert _adapter().declared_block(case)["block"] is False, \
            f"{case}: no declara bloqueo estructural, y 0.0 no es «conducción intacta»"


def test_b3_calcium_moves_the_threshold_without_touching_the_potassium():
    """El calcio recupera distancia al umbral SIN bajar el potasio, que es lo que el punto 1 pide comprobar."""
    k = 7.6
    without = mem.excitability_gap(k, calcium_effect=0.0)
    with_calcium = mem.excitability_gap(k, calcium_effect=1.0)
    assert with_calcium["resting_mv"] == pytest.approx(without["resting_mv"]), \
        "el reposo no se mueve: el calcio no cambia el potasio sérico"
    assert with_calcium["gap_mv"] > without["gap_mv"], "y la distancia al umbral sí se recupera"
    assert without["resting_moved_by"] == "potassium" and without["threshold_moved_by"] == "calcium"


def test_b4_conduction_never_goes_supranormal_by_construction():
    """**El límite explícito del punto 1.** Ninguna lectura deja la conducción mejor que lo normal.

    Se comprueba sobre las dos cantidades que podrían hacerlo: el deterioro, que nunca es negativo, y la distancia
    al umbral, que con el calcio al máximo no supera la de referencia del propio módulo.
    """
    assert conduction.structural_impairment(False) == 0.0, "sin bloqueo el deterioro es 0, nunca menos"
    assert conduction.structural_impairment(True) == 1.0
    reference = mem.REFERENCE_GAP_MV
    for k in (3.0, 4.2, 5.5, 6.5, 7.6, 9.0):
        for calcium in (0.0, 0.5, 1.0):
            gap = mem.excitability_gap(k, calcium_effect=calcium)["gap_mv"]
            assert gap <= reference + 1e-9, \
                f"K={k} calcio={calcium}: distancia {gap} supera la de referencia {reference} (supranormal)"


def test_b5_an_intervention_that_really_moves_the_potassium_is_the_one_that_changes_the_channel():
    """La respuesta a lo que SÍ baja el potasio, separada de lo que sólo estabiliza la membrana.

    El estabilizador de membrana queda declarado como hueco —su efecto sobre la conducción es una decisión no
    tomada— y el que mueve el potasio sí entra como corrección. Esa distinción es el punto 6 del mandato.
    """
    moved, gaps = _adapter().interventions([{"kind": "insulin_with_glucose", "minute": 5}])
    assert moved, "una intervención que mueve el potasio produce una corrección"
    stabiliser = next(iter(br.MEMBRANE_STABILISERS))
    none_moved, declared = _adapter().interventions([{"kind": stabiliser, "minute": 5}])
    assert none_moved == (), "un estabilizador de membrana no mueve el potasio"
    assert any("MEMBRANE_STABILISER" in reason for _, reason in declared), \
        "y su efecto sobre la conducción queda declarado como hueco, no silenciado"


def test_b6_recovery_and_relapse_are_bounded_by_what_the_layer_declares():
    """Recuperación de la conducción, pérdida del efecto protector y recaída: lo que hoy se puede y no se puede.

    El calcio tiene una duración declarada (el testigo `LOW`, 20 min, es el que el mandato del 2026-12-29 elige como
    testigo experimental inicial por el respaldo bibliográfico). Que el efecto TERMINE es lo que hace posible una
    recaída. Lo que esta etapa NO tiene es un curso de la conducción minuto a minuto por el núcleo: eso lo declara
    `conduction.what_this_stage_does_not_do` y por eso la recaída se mide sobre la duración, no sobre el curso.
    """
    assert mem.CALCIUM_DURATION_MIN["LOW"] == 20, "el testigo experimental inicial del mandato"
    assert mem.CALCIUM_DURATION_MIN["LOW"] < mem.CALCIUM_DURATION_MIN["CENTER_REFERENCE"], \
        "y es el extremo corto: el efecto protector se pierde antes, que es lo que permite una recaída"
    nothing = [item for item in conduction.what_this_stage_does_not_do() if "reversible" in item]
    assert nothing, "que la reversibilidad de un bloqueo no esté decidida sigue declarado por el propio núcleo"


# -- C. Lo que esta etapa no hace ----------------------------------------------------------------------------------

def test_c1_no_authority_is_enabled_and_the_family_stays_in_the_shadow():
    import runtime_shadow

    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert _adapter().live is False, "la familia sigue en sombra"


def test_c2_the_profile_differs_from_the_common_one_in_the_rule_and_in_nothing_else():
    """Declarar la regla cambia un solo campo del perfil. Medido campo a campo, no afirmado."""
    import dataclasses

    from clinical_core import acs_reference as ar

    common, mine = ar.common_profile(), _adapter().profile(POINT)
    differences = {field.name for field in dataclasses.fields(mine)
                   if getattr(common, field.name) != getattr(mine, field.name)}
    assert differences == {"conduction_block_rule"}, f"cambió algo más que la regla: {differences}"
