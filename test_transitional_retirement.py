"""El retiro de las dependencias transitorias redundantes: medido sobre pacientes, no sobre código.

Apartado 7 del mandato («retira dependencias transitorias redundantes») y apartado 10 (el informe muestra las
retiradas). Lo que estas pruebas protegen no es que el árbol compile: es que **ninguna cifra de ningún paciente se
movió**, y que lo que NO se retiró diga por qué, con la clase correcta.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import test_phase6_transition_analysis as tr
import test_transitional_retirement_analysis as rt

AQUI = Path(__file__).resolve().parent
#: La cabeza desde la que se abrió esta línea. El «antes» del detector se mide sobre un árbol de verdad cuando hay
#: uno a mano, y la prueba se salta —declarándolo— cuando no lo hay, en vez de fingir que midió.
CABEZA_BASE = "d20bc296"
#: La cabeza PROPIA de esta línea: su último commit antes de integrarse. Con `CABEZA_BASE` delimita el rango
#: inmutable de lo que esta línea hizo, que es de lo único que un título que dice «este ciclo» puede responder.
#: *[`TD-2500`, 2026-12-31]*
CABEZA_ETAPA = "0ea7337e"


# -- A · las dos clases están separadas, y no se mezclan en el conteo ----------------------------------------------

def test_a1_las_dos_clases_dicen_quien_decide_cada_una():
    """La confusión que este ciclo evita: un retiro de andamiaje es técnico; uno de fisiología heredada no lo es."""
    assert set(rt.CLASSES) == {"TRANSITIONAL_REDUNDANT", "LEGACY_PHYSIOLOGICAL"}
    redundante, heredada = rt.CLASSES["TRANSITIONAL_REDUNDANT"], rt.CLASSES["LEGACY_PHYSIOLOGICAL"]
    assert "no mueve ninguna cifra" in redundante["proof_of_redundancy"]
    assert "CAMBIA la cifra" in heredada["proof_of_redundancy"]
    assert "decisión docente" in heredada["who_decides"] and "False" in heredada["who_decides"]


def test_a2_cada_fila_declara_clase_estado_y_lo_que_la_bloquea():
    """Una fila sin retirar y sin bloqueo nombrado es una fila que miente: si nada la bloquea, ya se podía retirar."""
    for nombre, fila in rt.RETIREMENTS.items():
        assert fila["class"] in rt.CLASSES, nombre
        assert fila["status"] in ("RETIRED", "MEASURED_RETIRABLE_BUT_NOT_RETIRED", "NOT_RETIRABLE"), nombre
        assert fila["kind"] in ("A_MAGNITUDE", "A_RULE", "A_MECHANISM"), nombre
        assert fila["what_was_retired"], nombre
        if fila["status"] == "RETIRED":
            assert fila["blocked_by"] == (), (nombre, "lo retirado no puede tener bloqueo")
            assert fila["figures_moved"] == 0, nombre
        else:
            assert fila["blocked_by"], (nombre, "lo no retirado tiene que decir qué lo bloquea")


def test_a3_ninguna_dependencia_fisiologica_heredada_se_retiro_en_esta_linea():
    """El encargo lo dice: ésas no son de esta línea. El conteo no puede sumarlas a las redundantes."""
    conteo = rt.counts()
    assert conteo["legacy_physiological"]["retired"] == []
    assert conteo["legacy_physiological"]["not_retirable"], "y la fila existe, para que el cero tenga sujeto"
    retiradas = conteo["transitional_redundant"]["retired"]
    assert len(retiradas) == 6, retiradas
    assert all(rt.RETIREMENTS[n]["class"] == "TRANSITIONAL_REDUNDANT" for n in retiradas)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False, "si esto fuera True el bloqueo de la clase heredada sería falso"


# -- B · el detector que faltaba: la capa LEE en vez de volver a declarar -------------------------------------------

def test_b1_el_quinto_modo_de_volverse_un_motor_ya_tiene_detector():
    """Los otros cuatro tenían guarda en `transition_problems()`; éste estaba enunciado y sin medir."""
    assert tr.WHAT_WOULD_MAKE_IT_AN_ENGINE[4] == ("que recalcule física que el núcleo ya calcula, en vez de leerla")
    assert rt.restatement_problems() == [], rt.restatement_problems()
    # y los otros cuatro siguen verdes: este ciclo no aflojó ninguno
    assert tr.transition_problems() == [], tr.transition_problems()


def test_b2_el_detector_MUERDE_sobre_el_arbol_de_antes(tmp_path):
    """Un detector que no encuentra nada en el árbol donde el defecto estaba no mide nada.

    Se mide sobre la cabeza **real** desde la que se abrió esta línea, no sobre una fuente inventada, y el árbol de
    entonces se materializa **desde git** en vez de depender de que alguien tenga un worktree abierto: una prueba que
    se salta cuando falta un directorio de una máquina concreta no mide nada en ninguna otra.
    """
    import subprocess
    hecho = subprocess.run(["git", "archive", CABEZA_BASE, "clinical_core", "phase6_mechanisms"],
                           capture_output=True, cwd=str(AQUI))
    if hecho.returncode != 0:
        pytest.skip(f"la cabeza {CABEZA_BASE} no está en este clon: {hecho.stderr.decode()[:120]}")
    subprocess.run(["tar", "-x", "-C", str(tmp_path)], input=hecho.stdout, check=True)
    base = tmp_path
    assert (base / "phase6_mechanisms" / "bradycardia.py").is_file()
    problemas = rt.restatement_problems(base)
    assert any("RESTATES_A_CORE_MAGNITUDE" in p and "STRUCTURAL_BLOCK_DECLARED" in p for p in problemas), problemas
    assert any("DECLARED_TWICE_IN_THE_LAYER" in p and "ML_EQ_PER_ML_LOST" in p for p in problemas), problemas
    assert any("DECLARED_TWICE_IN_THE_LAYER" in p and "SENSITIVITY_WITNESSES" in p for p in problemas), problemas
    assert len(problemas) == 3, problemas


def test_b3_el_detector_muerde_sobre_una_fuente_construida_y_distingue_la_contradiccion(tmp_path):
    """Las dos direcciones: el mismo número con el mismo nombre es una copia; otro número, una contradicción."""
    (tmp_path / "clinical_core").mkdir()
    (tmp_path / "phase6_mechanisms").mkdir()
    (tmp_path / "clinical_core" / "x.py").write_text("UNA_COSA = 1.0\n", encoding="utf-8")
    (tmp_path / "phase6_mechanisms" / "y.py").write_text("UNA_COSA = 1.0\n", encoding="utf-8")
    copia = rt.restatement_problems(tmp_path)
    assert len(copia) == 1 and copia[0].startswith("RESTATES_A_CORE_MAGNITUDE"), copia
    (tmp_path / "phase6_mechanisms" / "y.py").write_text("UNA_COSA = 2.0\n", encoding="utf-8")
    contradice = rt.restatement_problems(tmp_path)
    assert len(contradice) == 1 and contradice[0].startswith("CONTRADICTS_A_CORE_MAGNITUDE"), contradice
    # y la duplicación dentro de la capa, con su propia dirección
    (tmp_path / "phase6_mechanisms" / "z.py").write_text("UNA_COSA = 2.0\n", encoding="utf-8")
    dos_veces = [p for p in rt.restatement_problems(tmp_path) if p.startswith("DECLARED_TWICE_IN_THE_LAYER")]
    assert len(dos_veces) == 1, rt.restatement_problems(tmp_path)
    (tmp_path / "phase6_mechanisms" / "z.py").write_text("UNA_COSA = 3.0\n", encoding="utf-8")
    divergen = [p for p in rt.restatement_problems(tmp_path) if p.startswith("DECLARED_TWICE_AND_DIVERGENT")]
    assert len(divergen) == 1, rt.restatement_problems(tmp_path)


def test_b3b_el_detector_dice_que_NO_cuenta_y_lo_cumple():
    """Un detector sin su lista de exclusiones parece que no vio nada. Las cuatro exclusiones son medibles."""
    assert len(rt.WHAT_THE_DETECTOR_DOES_NOT_COUNT) == 4
    # el vocabulario compartido: mismo nombre y mismo valor en la capa y en el núcleo, y aun así NO es un problema
    import phase6_mechanisms.membrane_excitability as mem
    from clinical_core import vascular_support as vs
    assert mem.WITNESS_NAMES == vs.WITNESS_NAMES == ("LOW", "CENTER_REFERENCE", "HIGH")
    assert not any("WITNESS_NAMES" in p for p in rt.restatement_problems()), "una convención no es una copia"
    # la coincidencia de valor con otro significado: mismo valor, otro nombre, y tampoco es un problema
    import phase6_mechanisms.lactate as lac
    from clinical_core import gi_reference as gr
    assert tuple(lac.INCONSISTENT_TODAY) == tuple(gr.GI_CASES)
    assert not any("INCONSISTENT_TODAY" in p for p in rt.restatement_problems())
    # y el límite que sí es un agujero queda nombrado con su deuda
    assert any("TD-1850" in nota for nota in rt.WHAT_THE_DETECTOR_DOES_NOT_COUNT)


def test_b4_lo_retirado_se_LEE_de_su_dueno_por_identidad_y_no_por_igualdad():
    """Dos literales iguales son iguales y no son el mismo objeto: el `is` es lo que distingue leer de recopiar.

    Hace falta además del detector por nombre y valor, porque una de las dos constantes del bloqueo se llamaba
    distinto en la capa (`STRUCTURAL_BLOCK_NONE`) que en el núcleo (`STRUCTURAL_BLOCK_NOT_DECLARED`), y un detector
    por nombre no la habría visto nunca.
    """
    leido = rt.reads_its_owner()
    assert len(leido) == 5
    for nombre, fila in leido.items():
        assert fila["is_the_owners"], (nombre, "sigue declarado en la capa en vez de leído")
        assert fila["equal"]


def test_b5_la_regla_del_escape_se_lee_y_el_respaldo_del_testigo_NO_se_delego():
    """Las dos mitades. Delegar también el respaldo habría movido dos cifras, así que no se delegó."""
    medido = rt.the_rule_is_read()
    assert medido["declared_branch_matches_the_core"], medido["declared_branch"]
    assert medido["witnesses_whose_fallback_differs_from_the_core"] == ["CENTER_REFERENCE", "LOW"], medido
    # y la lectura del núcleo es más ESTRICTA que la que había: un escape declarado no positivo falla cerrado
    import phase6_mechanisms.bradycardia as mech
    from clinical_core.state import CoreInvariantError
    with pytest.raises(CoreInvariantError):
        mech.sustained_rate_bpm(75.0, "complete_block", "LOW", declared_escape_bpm=0.0)


# -- C · las cifras de los pacientes: cero movidas, y la comparación no es vacua ------------------------------------

def test_c1_ninguna_cifra_de_ningun_paciente_se_movio():
    """La prueba del retiro. Se repone en la capa lo que declaraba antes y se compara hoja por hoja.

    LO QUE SÍ SE EXIGE QUE NO CAMBIE, y es la diferencia con una enmienda: **también el digesto** de la trayectoria.
    Una enmienda lo mueve porque cubre el perfil y el perfil gana un campo; un retiro en la capa transitoria no toca
    el perfil, así que un digesto que se moviera significaría que tocó el núcleo sin declararlo.
    """
    medido = rt.figure_movement()
    assert medido["figures_moved"] == 0, medido["where"]
    assert medido["leaves_compared"] > 1000, medido["leaves_compared"]
    assert (medido["derived_rows"], medido["state_rows"]) == (122, 122), medido
    assert medido["digests_unchanged"], medido["digests"]


@pytest.mark.parametrize("clave, valor, minimo", [
    (("phase6_mechanisms.bradycardia", "STRUCTURAL_BLOCK_DECLARED"), 0.9, 18),
    (("phase6_mechanisms.bradycardia", "STRUCTURAL_BLOCK_NONE"), 0.4, 78),
    (("phase6_mechanisms.arrival_deficit", "ML_EQ_PER_ML_LOST"), 1.3, 16),
    (("phase6_mechanisms.arrival_deficit", "SENSITIVITY_WITNESSES"), (0.5, 1.0, 1.5), 16),
])
def test_c2_la_comparacion_MUERDE_con_un_numero_distinto(clave, valor, minimo):
    """Si las cifras no se movieran con otro número, el cero de arriba no diría nada.

    Las cuatro magnitudes retiradas, una por una. La reposición tiene que alcanzar también los valores **por
    omisión** ya atados de las funciones que llevan la magnitud horneada: sin eso, dos de estos cuatro controles
    daban 0 y el cero de `test_c1` habría sido cierto por la razón equivocada. Así se descubrió.
    """
    valores = dict(rt.WHAT_THE_LAYER_DECLARED_BEFORE)
    valores[clave] = valor
    medido = rt.figure_movement(valores)
    assert medido["figures_moved"] >= minimo, (clave, medido["figures_moved"])


def test_c2b_el_cero_del_interruptor_se_declara_vacuo_en_vez_de_contarse():
    """El interruptor es un NOMBRE: ninguna cifra puede depender de él, así que su cero no lo prueba la comparación.

    Decirlo importa porque las otras cinco filas sí lo prueban midiendo, y mezclarlas haría pasar por medido algo
    que no lo está. Medido: cambiarlo mueve exactamente las mismas cifras que no cambiarlo, es decir ninguna.
    """
    fila = rt.RETIREMENTS["arrival_deficit.SWITCH"]
    assert fila["figures_moved"] == 0 and fila["figures_moved_is_vacuous"]
    valores = dict(rt.WHAT_THE_LAYER_DECLARED_BEFORE)
    valores[("phase6_mechanisms.arrival_deficit", "SWITCH")] = "un_interruptor_que_nadie_declaro"
    assert rt.figure_movement(valores)["figures_moved"] == 0
    con_vacuo = [n for n, f in rt.RETIREMENTS.items() if f.get("figures_moved_is_vacuous")]
    assert con_vacuo == ["arrival_deficit.SWITCH"], con_vacuo


def test_c3_las_cifras_de_los_cuatro_pacientes_del_banco_siguen_siendo_las_que_el_plan_midio():
    """El plan de §6 se escribió el 2026-12-28, antes de la séptima enmienda, de la octava y de la duodécima familia.
    Que siga siendo cierto se **comprueba**, no se asume: es lo primero que un retiro tiene que volver a medir.
    """
    import clinical_cases as cc
    import phase5_families.bradycardia as familia
    from clinical_core import conduction as x6
    declaran, en_bloqueo, acuerdos = 0, 0, 0
    escapes = []
    for case_id in familia.CASES:
        variante = next(v for v in cc.FAMILIES[familia.FAMILY]["variants"] if v["id"] == case_id)
        escape = dict(dict(variante.get("engine") or {}).get("bradycardia") or {}).get("escape_rate")
        declaran += int(escape is not None)
        escapes.append(escape)
        if familia.conduction_reading(case_id)["conduction_state"] != "complete_block":
            continue
        en_bloqueo += 1
        del_nucleo = x6.rhythm_under_block(block_is_declared=True, declared_escape_bpm=escape,
                                           rule=x6.DECLARED_BLOCK_GOVERNS)["rhythm"].rate_bpm
        if familia.sustained_reading(case_id)["sustained_rate_bpm"] == del_nucleo:
            acuerdos += 1
    medido = tr.CONDUCTION_RETIREMENT["measured_equivalence"]
    assert (len(familia.CASES), declaran, en_bloqueo, acuerdos) == (
        medido["cases_in_the_bank"], medido["cases_declaring_their_own_escape"],
        medido["cases_in_complete_block"], medido["cases_where_layer_and_core_agree_exactly"])
    assert escapes == [38, 32, 40, 38], escapes
    assert familia.sustained_reading("bradycardia_avb3_78f")["sustained_rate_bpm"] == 32.0


# -- D · lo que NO se retiró, y por qué ------------------------------------------------------------------------------

def test_d1_la_via_estructural_sigue_en_la_capa_y_su_retiro_sigue_bloqueado():
    """Lo medido es que es retirable; lo entregado NO es el retiro. Los tres bloqueos se comprueban, no se citan."""
    fila = rt.RETIREMENTS["bradycardia: la vía estructural entera"]
    assert fila["status"] == "MEASURED_RETIRABLE_BUT_NOT_RETIRED" and len(fila["blocked_by"]) == 3
    # 1. la etapa sigue CANDIDATE
    import runtime_shadow as rs
    import test_phase2_amendment_6_lineage as linaje
    assert linaje.ev.successor_status(linaje.entry()) == rs.CANDIDATE
    # 2. la regla sigue UNSET en el perfil del árbol
    from clinical_core.derived import CoreProfile
    assert CoreProfile().conduction_block_rule is None
    # 3. y el itinerario sigue diciendo que falta la revisión de pacientes completos
    paso = tr.MECHANISM_ITINERARY["structural_conduction_block"]
    assert paso["next_step"] == "COMPLETE_PATIENT_REVIEW" and paso["blocked_by"]
    # y la vía sigue entera aquí: la capa conserva las tres entradas, no sólo la estructural
    import phase6_mechanisms.bradycardia as mech
    assert mech.conduction_impairment(9.0, 0.0, "CENTER_REFERENCE") > 0.0, "el potasio sigue en la capa"
    assert mech.conduction_impairment(4.0, 0.8, "CENTER_REFERENCE") > 0.0, "el fármaco sigue en la capa"
    assert mech.conduction_impairment(4.0, 0.0, "CENTER_REFERENCE", mech.STRUCTURAL_BLOCK_DECLARED) == 1.0


def test_d2_lo_que_el_nucleo_NO_cubre_sigue_entero_en_la_capa():
    """Un plan que sólo dijera lo que el núcleo cubre haría creer que la capa puede irse entera. No puede."""
    no_cubre = " ".join(tr.CONDUCTION_RETIREMENT["what_the_core_does_NOT_cover"]).lower()
    for pieza in ("potasio", "membrana", "farmacológico", "calcio", "reserva cronotrópica"):
        assert pieza in no_cubre, pieza
    import phase6_mechanisms.bradycardia as mech
    import phase6_mechanisms.membrane_excitability as mem
    assert mech.POTASSIUM_WITNESSES and mem.REFERENCE_RESTING_MV == -90.0
    assert tr.DESTINATIONS["membrane_excitability"]["blocked_by"], "la membrana sigue bloqueada y no se promovió"


def test_d3_la_cobertura_de_la_conduccion_dice_cual_se_LEE_y_cual_se_declaraba():
    """Las cuatro cosas que §6 dice que el núcleo cubre, y de cuáles la capa guardaba una segunda copia."""
    assert len(rt.CONDUCTION_COVERAGE) == 4
    assert all(fila["layer_now"] == "READS" for fila in rt.CONDUCTION_COVERAGE.values())
    antes = [n for n, f in rt.CONDUCTION_COVERAGE.items() if "declaraba" in f["layer_was"]
             or "reescribía" in f["layer_was"]]
    assert len(antes) == 2, antes          # dos de las cuatro se volvían a declarar; las otras dos ya se leían


def test_d4_por_que_la_cifra_heredada_no_se_mueve_esta_MEDIDO_y_no_citado():
    """El encargo pide mover «0 de 26» o medir por qué no se puede. Esto es lo segundo, con los tres hechos.

    Los tres son comprobables por separado y ninguno se arregla midiendo mejor. El tercero —si el linaje acepta el
    núcleo activo— se lee del árbol y **no** se exige `False`: bajo la vista previa de certificación vale `True`, que
    es justamente para lo que la vista previa existe, y una guarda que exigiera `False` se pondría roja sin que nada
    estuviera mal.
    """
    porque = rt.WHY_THE_LEGACY_FIGURE_CANNOT_MOVE
    assert porque["the_figure"] == "0 de 26" and len(porque["facts"]) == 3
    assert "PHASE12_GI_EFFECTIVE_MATRIX" in porque["the_source"]
    # y la fila de la que sale la cifra está donde dice que está, con el valor que dice
    fila = (AQUI / "docs" / "PHASE12_GI_EFFECTIVE_MATRIX.md").read_text(encoding="utf-8")
    assert "| mecanismos heredados retirados | **0 de 26** |" in fila
    hechos = rt.legacy_figure_facts()
    assert hechos["overwrites_not_replaces"], "el primer hecho: la autoridad escribe encima"
    assert hechos["authority_domain_is_pressure_only"] == ("dbp", "map", "sbp"), hechos
    assert hechos["sealed_modules_hold_the_executed_readers"] == ("family_engine.py", "clinical_cases.py")
    assert hechos["runtime_authority_flag"] is False
    assert isinstance(hechos["active_lineage_is_certified"], bool)
    # y el denominador no se reinterpreta: TD-830 ya midió qué cuenta
    assert "TD-830" in porque["do_not_reinterpret"]
    assert "TD-830" in (AQUI / "docs" / "REGISTRO_DEUDA_TECNICA.md").read_text(encoding="utf-8")


def test_d5_la_cifra_heredada_sigue_en_cero_y_este_ciclo_no_la_toco():
    """Lo que esta línea NO hizo, dicho con el mismo rigor que lo que hizo."""
    informe = (AQUI / "docs" / "PHASE14_INFORME_ANTES_DESPUES.md").read_text(encoding="utf-8")
    assert "| mecanismos heredados retirados | 0 / 26 | **0 / 26** |" in informe, (
        "si esta fila cambiara, el conteo de esta línea tendría que explicarlo")
    assert rt.counts()["legacy_physiological"]["retired"] == []


# -- E · este ciclo no tocó nada de lo prohibido ---------------------------------------------------------------------

#: Lo que el encargo de esta línea prohíbe tocar. Se mide en dos piezas; ver `test_e1`.
PROHIBIDOS = ("clinical_core/", "validation/", "family_parser.py", "active_order_context.py", "family_engine.py",
              "clinical_cases.py", "cognitive_generator.py", "runtime_authority.py", "perfusion_view/grant.py",
              "runtime_pressure_snapshot.py", "runtime_tone_snapshot.py", "docs/PHASE14_FOTO_ANTES_GI.json")
#: De esa lista, lo que ninguna línea puede mover **sobre el árbol de hoy** y que `test_stage_scope` no cubre ya por
#: su cuenta (el núcleo por el linaje, `validation/`, el lector, el motor y el banco por congelados).
CONGELADO_ADEMAS = ("perfusion_view/grant.py", "runtime_pressure_snapshot.py", "runtime_tone_snapshot.py",
                    "docs/PHASE14_FOTO_ANTES_GI.json")


def test_e1_no_se_toco_el_nucleo_ni_el_lector_ni_ninguna_concesion():
    """*[`TD-2500`, 2026-12-31: el diff iba de la cabeza base al árbol de HOY, y el título dice «este ciclo». Una vez
    integrada la línea, ese rango contiene el trabajo de **todas** las demás, así que la guarda señalaba como propio lo
    ajeno: hoy señalaba `runtime_authority.py`, que cambió el 2026-12-31 a las 15:38 y a las 17:37 por la línea de la
    sustitución efectiva (P14-SUB, apartado 3 del mandato), con todo derecho y con su bandera apagada por omisión.
    Medido: en el rango PROPIO de esta línea (`d20bc296..0ea7337e`, nueve archivos) no hay **ninguna** ruta prohibida, y
    desde `d20bc296` la única de la lista que el árbol movió es ésa.
    QUÉ PROTEGÍA ANTES: que ninguna ruta prohibida apareciera en el diff de la cabeza base al árbol de hoy --lo que, ya
    integrada la línea, deja de ser una afirmación sobre esta línea--. QUÉ PROTEGE AHORA, en dos piezas que muerden las
    dos: (1) el rango propio e inmutable de la línea no toca ninguna ruta prohibida, ni una; (2) sobre el árbol de hoy,
    la regla de `test_stage_scope` --nada congelado se movió, toda ruta del núcleo está declarada por el linaje, ningún
    registro sellado se reescribió ni se borró-- más las concesiones y las instantáneas que esa regla no nombra. Lo
    único que pierde la protección sobre el árbol entero es `runtime_authority.py`, que es exactamente la ruta que otra
    línea cambió con autorización; sigue protegida sobre el rango propio.]*"""
    # *[`TD-2502`, 2027-01-01: la pieza del rango propio vive ahora en `test_stage_scope`, con la comparación
    # ruta-o-directorio y su control positivo. Era la cuarta copia; lo que esta prueba afirma no cambia.]*
    import test_stage_scope as scope

    # (1) el rango propio de la línea: inmutable, y es de lo único que el título puede responder
    propio = scope.stage_range_touches(CABEZA_BASE, CABEZA_ETAPA, PROHIBIDOS, root=AQUI)
    if not propio["available"]:
        pytest.skip(propio["why"])
    assert propio["touched"], "el rango propio tiene que ver algo, o no está midiendo"
    assert propio["forbidden_touched"] == [], propio

    # (2) The real tree remains guarded. The later A9 grant succession is
    # permitted only as a pure rebind with both earlier sealed bodies intact.
    import ast
    import subprocess
    from perfusion_view import grant
    original = subprocess.check_output(
        ["git", "show", f"{CABEZA_BASE}:perfusion_view/grant.py"], cwd=AQUI).decode()
    live = (AQUI / "perfusion_view/grant.py").read_text()
    def definitions(source):
        out = {}
        for node in ast.parse(source).body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else (node.target,)
                for target in targets:
                    if isinstance(target, ast.Name):
                        out[target.id] = ast.dump(node, include_attributes=False)
            elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                out[node.name] = ast.dump(node, include_attributes=False)
        return out
    before, after = definitions(original), definitions(live)
    selectors = {"_SPECS", "REGISTERED_GRANTS", "SUPERSEDED", "LIVE_GRANT_ID", "LIVE_GRANT",
                 "LIVE_GRANT_FINGERPRINT", "LIVE_CORE_VERSION", "LIVE_CORE_DIGEST", "LIVE_ACTIVATION_CONDITIONS"}
    assert {"_BODY", "_BODY_V2", "GRANT_FINGERPRINT", "GRANT_FINGERPRINT_V2"} <= set(before)
    for name in set(before) - selectors:
        assert before[name] == after[name], name
    assert grant.GRANT_ID_V2 in grant.SUPERSEDED
    for body in grant.GRANTS_BY_ID.values():
        assert grant.fingerprint_of(dict(body)) == body["fingerprint"]
        assert grant.grant_problems(body) == []
    assert grant.LIVE_GRANT["lineage_rebind"]["kind"] == "PURE_LINEAGE_REBIND"
    extras = tuple(path for path in CONGELADO_ADEMAS if path != "perfusion_view/grant.py")
    assert scope.problems(CABEZA_BASE, extra_frozen=extras) == [], scope.drift(CABEZA_BASE, extra_frozen=extras)



def test_e2_la_capa_sigue_sin_ser_alcanzable_por_la_aplicacion():
    """Hacer que la capa LEA el núcleo no puede abrir un camino del tiempo de ejecución hacia él."""
    import test_shadow_core_isolation as aislamiento
    assert "phase6_mechanisms" in aislamiento.DEVELOPMENT_ONLY_PACKAGES
    assert "phase6_mechanisms" not in aislamiento._reachable(aislamiento.RUNTIME_ROOTS)
    assert tr.reached_by_the_application() == {}
    assert all(cuantos == 0 for cuantos in tr.writes_state().values()), tr.writes_state()


def test_e3_el_censo_de_modulos_de_la_capa_no_se_movio():
    """Un retiro que borrara un módulo movería el censo; éste no borra ninguno: retira declaraciones, no archivos."""
    assert len(tr.modules()) == len(tr.DESTINATIONS) == 11
    assert len(tr.amendments()) == 10
    leen = sorted(k for k, v in tr.imports_the_core().items() if v)
    assert len(leen) == 6, leen             # `bradycardia` ya leía el núcleo: añadir una lectura no mueve la cifra
