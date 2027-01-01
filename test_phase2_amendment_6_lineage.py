"""PHASE2_AMENDMENT_6: que la etapa esté bien abierta, que no cambie nada y que el linaje siga reconstruyendo.

Lo que protege: que la Enmienda 5 certificada se preserve ENTERA y se recompute desde el árbol vivo; que el cierre
histórico y las enmiendas 1, 2, 3 y 4 sigan reconstruyendo a través de esta etapa; que el campo nuevo esté `None` por
omisión y que, por tanto, **ningún comportamiento comprometido cambie**; que el mecanismo no introduzca **ninguna
magnitud**; y que el estado de la enmienda se lea de su registro y no de una constante.

Lo que NO protege: nada está certificado todavía. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el
estado declarado de una enmienda recién abierta y no un defecto. Ninguna magnitud está aprobada, la regla está
**definida y no elegida**, y la membrana **no** se promueve aquí.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_6 as a6
from clinical_core import conduction as x6

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_6.json"


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def entry():
    """La entrada de linaje de ESTA etapa, resuelta POR SU NOMBRE y no por su posición.

    Antes era ``CORE_LINEAGE[-1]``, que al abrir la séptima pasó a nombrar a otra etapa: la prueba seguía verde en lo
    que afirmaba, pero lo afirmaba de la etapa equivocada. Buscarla por nombre falla si la entrada desaparece, que es
    lo que estas pruebas deben proteger.
    """
    found = [member for member in rs.CORE_LINEAGE if member.version_id == "PHASE2_AMENDMENT_6"]
    assert len(found) == 1, [member.version_id for member in rs.CORE_LINEAGE]
    return found[0]


@pytest.fixture(autouse=True)
def _sixth_amendment_tree(request):
    """PHASE2_AMENDMENT_7: este archivo prueba lo que la SEXTA enmienda dejó, así que lee el árbol tal como ella lo
    dejó —las inserciones de la séptima etapa revertidas y su campo de perfil y sus archivos ocultos—. El árbol vivo
    tiene sus propias pruebas, en el archivo de la séptima. Es la misma adaptación que la apertura de la sexta obligó
    a hacerle al archivo de la quinta, y por la misma razón: una etapa sólo sabe deshacer SUS inserciones, así que
    preguntarle directamente al árbol vivo la deja leyendo bytes que ella no escribió.

    El árbol se le pide a la etapa MÁS NUEVA, resuelta desde el linaje (TD-185), y no a una etapa nombrada.
    """
    # *[2026-12-29, `TD-690`, FD-A7-17]* No se instala para las pruebas marcadas `live_core_tree`, cuyo asunto es el
    # núcleo VIVO —la compuerta del linaje y el veredicto del cierre— y no el árbol de esta enmienda. Por qué, medido:
    # una vista histórica compone sobre la etapa activa y DISTORSIONA lo que la cadena responde (bajo ella el accesor de
    # la etapa activa recomputa el digesto de su PREDECESORA, y la guarda del cierre informa `touched: [15 archivos]`),
    # así que una pregunta sobre el árbol vivo hecha bajo la vista no habla de lo que dice hablar. Lo que lee el árbol de
    # ESTA enmienda no cambia en nada: sigue bajo la vista, prueba por prueba.
    if request.node.get_closest_marker("live_core_tree"):
        yield
        return
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        if newest.REVISION != "PHASE2_AMENDMENT_6":
            newest.amendment_6_tree(patch)
        ev.core_lineage_cache_clear()
        yield
        ev.core_lineage_cache_clear()


# -- A. la etapa, y qué declara ----------------------------------------------------------------------------------
def test_a1_la_etapa_declara_su_predecesor_sus_archivos_y_su_registro():
    assert a6.REVISION == "PHASE2_AMENDMENT_6" and a6.PREDECESSOR == "PHASE2_AMENDMENT_5"
    # PHASE2_AMENDMENT_7: bajo la fixture de árbol de arriba, la séptima ENSANCHA `a6.OWN` con sus dos archivos, para
    # que la vista de esta etapa los oculte; lo propio de esta etapa son los dos primeros y lo añadido es exactamente
    # lo de las etapas de encima, que es lo que se comprueba en vez de aflojar la igualdad.
    # *[2026-12-31, PHASE2_AMENDMENT_8]* Ahora hay DOS etapas por encima y `a6.OWN` lleva seis archivos: los dos
    # suyos, los dos de la séptima y los dos de la octava. Comparar con `NEWEST.OWN` acertaba sólo mientras hubo una
    # sola encima, así que se compara con lo propio de CADA etapa posterior, resuelto desde el linaje (`TD-901`).
    from test_core_stage import NEWEST as _newest, own_of_stages_after
    assert a6.OWN[:2] == ("clinical_core/amendment_6.py", "clinical_core/conduction.py")
    if _newest.REVISION != "PHASE2_AMENDMENT_6":
        assert tuple(a6.OWN[2:]) == own_of_stages_after("PHASE2_AMENDMENT_6"), \
            "lo añadido por la vista es exactamente lo propio de cada etapa posterior"
    else:
        assert a6.OWN[2:] == ()
    assert a6.RECORD == RECORD and RECORD.exists()
    assert set(a6.REVERSAL) == {"clinical_core/derived.py", "clinical_core/decision_pack.py"}
    assert a6.NEW_COMMON == (), "los dos archivos ya eran de la quinta: su reversión no necesita ampliarse"


def test_a2_no_anade_nada_al_nucleo_ejecutable_y_eso_es_una_afirmacion():
    """`integration` no importa el lector de la conducción: lo lee la capa de desarrollo de la Fase 3, en la sombra."""
    assert a6.EXECUTABLE_ADDITIONS == ()
    for name in ("integration.py", "derived.py", "state.py", "collapse_architecture.py", "decision_pack.py"):
        texto = (ROOT / "clinical_core" / name).read_text(encoding="utf-8")
        assert "import conduction" not in texto and "from .conduction" not in texto, name
    # y el módulo de etapa sí lo importa, porque es su archivo
    assert "from . import conduction as x6" in (ROOT / "clinical_core" / "amendment_6.py").read_text(encoding="utf-8")


# -- B. invariancia: con el campo UNSET no cambia nada --------------------------------------------------------------
def test_b1_el_campo_esta_unset_por_omision_y_el_lector_no_se_consulta():
    from clinical_core.derived import DEFAULT_PROFILE, PARAMETERS, PROVISIONAL
    for name in x6.NEW_PROFILE_FIELDS:
        assert getattr(DEFAULT_PROFILE, name) is None, name
        assert name in PARAMETERS and PARAMETERS[name][0] == PROVISIONAL, name
        assert "UNSET" in PARAMETERS[name][1], name
    # y con la regla en None el lector devuelve «no consultado» y ningún ritmo
    leido = x6.rhythm_under_block(block_is_declared=True, declared_escape_bpm=32.0, rule=None)
    assert leido["consulted"] is False and leido["rhythm"] is None and leido["impairment"] is None


#: El único sitio del árbol autorizado a declarar la regla, y la decisión que lo autoriza. Hasta el 2026-12-29 no
#: había ninguno y esta prueba exigía cero; el punto 1 del mandato de ese día dice «Autorizo declarar
#: `conduction_block_rule` experimentalmente en los casos pertinentes, utilizando el bloqueo estructural ya declarado
#: por cada paciente, sin introducir magnitudes nuevas», y la familia de la bradicardia es la que lo hace.
DECLARED_BY = {"bradycardia.py": "punto 1 del mandato del 2026-12-29, sólo desarrollo y sólo en sombra"}


def test_b2_solo_la_familia_autorizada_declara_la_regla():
    """La regla sigue sin ser del árbol: la declara UN sitio, el autorizado, y ningún otro.

    Esta prueba exigía CERO declarantes, porque hasta el 2026-12-29 la regla estaba definida y no elegida. Ahora hay
    exactamente uno, por una decisión docente citada en `DECLARED_BY`, y lo que protege no se pierde: un declarante
    nuevo que nadie haya autorizado la pone roja igual que antes, y el perfil comprometido sigue trayendo la regla en
    `None`, que es lo que de verdad decide si el mecanismo corre (lo comprueba `test_b1`).
    """
    culpables = []
    for path in sorted(ROOT.glob("*.py")) + sorted((ROOT / "clinical_core").rglob("*.py")) \
            + sorted((ROOT / "phase5_families").rglob("*.py")):
        if path.name in ("conduction.py", "amendment_6.py", "derived.py") or path.name.startswith("test_"):
            continue
        if "conduction_block_rule=" in path.read_text(encoding="utf-8"):
            culpables.append(path.name)
    assert sorted(culpables) == sorted(DECLARED_BY), \
        f"declarantes no autorizados: {sorted(set(culpables) - set(DECLARED_BY))}"
    from clinical_core.derived import CoreProfile
    assert CoreProfile().conduction_block_rule is None, \
        "el perfil comprometido sigue sin la regla: declararla es cosa de quien construye el suyo"


def test_b3_el_curso_de_los_dos_pacientes_es_IDENTICO_al_del_arbol_sin_esta_etapa():
    """La invariancia MEDIDA, no declarada, y por el camino que no puede ser una tautología: los dos pacientes de la
    familia migrada se corren sesenta minutos sobre el árbol VIVO y sobre el árbol tal como lo dejó la QUINTA —donde
    este campo no existe— y las dos series tienen que ser la misma, fila por fila.

    LO QUE SÍ CAMBIA, y se declara en vez de esconderse: el **digesto** de la trayectoria, porque cubre el PERFIL y
    el perfil ganó un campo. No es el curso: los 61 estados y las 61 derivadas de cada paciente son idénticos. La
    prueba exige las dos cosas —que el curso no cambie Y que el digesto sí—, porque un digesto que no se moviera
    significaría que no cubre la forma del perfil, y entonces no protegería lo que dice proteger.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration
    from clinical_core import tone_domain as x1
    from clinical_core.derived import CoreProfile

    def curso():
        """Sesenta minutos REALES del núcleo sobre los dos pacientes del banco, no una instantánea de parámetros."""
        adaptador = rsf.ADAPTERS["gi_bleed"].witness("CENTER_REFERENCE")
        salida = []
        for case_id in adaptador.cases:
            # `CENTER_REFERENCE` es el nombre de un TESTIGO: es lo que `witness` pide, y **no** lo que piden
            # `anchors` ni `profile`, que piden un nombre de PUNTO. Pasarlo a `profile` caía en silencio al
            # extremo superior creyendo medir el centro, hasta que el adaptador empezó a rechazar la cadena
            # desconocida. *[`TD-960`: la mitad de `anchors` siguió llevando el nombre del testigo hasta que la
            # frontera común la rechazó, porque `anchors()` no leía el punto. Medido: el curso de los dos
            # pacientes es IDÉNTICO con el punto comprometido, digesto incluido.]* Medido antes de tocarlo:
            # `profile(COMMITTED) == profile("midpoint")` es True, así que el centro ratificado y el perfil
            # comprometido son el MISMO perfil y esto no elige ninguna magnitud: corrige el espacio de nombres.
            trayectoria = integration.run(adaptador.anchors(case_id, rsf.COMMITTED), (), 60,
                                          adaptador.profile(rsf.COMMITTED))
            salida.append({"case_id": case_id, "digest": trayectoria.digest(),
                           "derived": [str(fila) for fila in trayectoria.derived()],
                           "states": [str(fila) for fila in trayectoria.states]})
        return salida

    vivo = curso()
    patcher = x1._Patcher()
    try:
        a6.amendment_5_tree(patcher)
        assert "conduction_block_rule" not in CoreProfile.__dataclass_fields__, \
            "bajo el árbol de la quinta el campo de esta etapa no existe: por eso la comparación mide algo"
        sin_la_etapa = curso()
    finally:
        patcher.restore()
    assert "conduction_block_rule" in CoreProfile.__dataclass_fields__, "y la vista se restauró"

    assert [fila["case_id"] for fila in vivo] == ["gi_bleed_57m", "gi_bleed_72f"]
    for con, sin in zip(vivo, sin_la_etapa):
        assert len(con["derived"]) == len(con["states"]) == 61, (con["case_id"], len(con["derived"]))
        assert con["derived"] == sin["derived"], f'{con["case_id"]}: el curso observable cambió'
        assert con["states"] == sin["states"], f'{con["case_id"]}: el estado interno cambió'
        assert con["digest"] != sin["digest"], \
            f'{con["case_id"]}: el digesto NO se movió, así que no cubre la forma del perfil'


# -- C. el linaje sigue reconstruyendo -------------------------------------------------------------------------
def test_c1_la_enmienda_5_se_reconstruye_byte_a_byte_y_su_digesto_recomputa():
    assert all(a6.proofs().values()), a6.proofs()
    assert a6.amendment_5_digest_now() == a6.AMENDMENT_5_DIGEST
    dicho = a6.amendment_5_verifies()
    assert dicho["verifies"] is True and dicho["member"] == "PHASE2_AMENDMENT_5"


def test_c2_el_cierre_y_las_cuatro_enmiendas_anteriores_recomputan_a_traves_de_esta_etapa():
    cierre = a6.historical_closure_verifies()
    assert cierre["reversal_proven"] and cierre["closure_digest_recomputes"] and cierre["common_untouched"]
    assert a6.amendment_4_digest_now() == a6.AMENDMENT_4_DIGEST
    assert a6.amendment_3_digest_now() == a6.AMENDMENT_3_DIGEST
    assert a6.amendment_2_digest_now() == a6.AMENDMENT_2_DIGEST
    assert a6.amendment_1_verifies()["digest_recomputes"] is True


def test_c3_el_linaje_la_lleva_como_sexto_miembro_con_su_registro():
    entrada = entry()
    assert entrada.version_id == "PHASE2_AMENDMENT_6" and entrada.parent == "PHASE2_AMENDMENT_5"
    assert entrada.reversal == "clinical_core.amendment_6"
    assert entrada.record == "docs/revision/PHASE2_AMENDMENT_6.json"
    assert entrada.digest == a6.amended_core_digest_now(), "el digesto del linaje es el del árbol vivo"
    # y la quinta sigue ahí, intacta y certificada. Por NOMBRE, no por posición: al abrir la séptima, `[-2]` pasó a
    # nombrar a esta misma etapa y la comprobación habría hablado de otra.
    quinta = [member for member in rs.CORE_LINEAGE if member.version_id == "PHASE2_AMENDMENT_5"]
    assert len(quinta) == 1, [member.version_id for member in rs.CORE_LINEAGE]
    quinta = quinta[0]
    assert quinta.digest == a6.AMENDMENT_5_DIGEST
    assert ev.successor_status(quinta) == "CERTIFIED"


def test_c4_una_insercion_no_declarada_rompe_la_reversion():
    """Control negativo: la reconstrucción es una PRUEBA, no una afirmación."""
    texto = a6._live_text("clinical_core/derived.py") + "\n# una línea que nadie declaró\n"
    assert a6.proved("clinical_core/derived.py", texto) is False
    assert a6.proved("clinical_core/derived.py") is True, "y la real sigue probando"


# -- D. abierta: el estado sale del registro y la compuerta lo obedece ---------------------------------------------
@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
@pytest.mark.real_core_lineage
def test_d1_el_registro_dice_candidate_y_la_compuerta_la_rechaza_nombrando_la_condicion():
    """*[2027-01-01, `TD-2550`: **INVERTIDA** en su segunda mitad, no borrada.]* La primera mitad --que el registro de
    la sexta dice `CANDIDATE` y que ese registro está LIGADO a esta entrada del linaje-- no se toca, y el apartado 4
    del mandato la protege expresamente: certificó la octava **sin** marcar retrospectivamente la sexta ni la séptima.

    La segunda mitad afirmaba que la compuerta VIVA rechaza. Eso era cierto mientras el núcleo activo fuera un
    candidato, y el comentario de abajo ya lo anticipaba al derivar el nombre del motivo en vez de fijarlo. Al
    certificarse la octava la compuerta viva acepta, y lo que esta prueba tiene que seguir protegiendo es la
    **implicación**, no el resultado de hoy: si la sexta fuera el núcleo activo, la compuerta la rechazaría nombrando
    su estado y su etapa. Se mide con la condición real, sin inyectar nada --la compuerta obedece al registro del
    miembro activo, y el de la sexta dice `CANDIDATE`--, y el motivo se sigue exigiendo cuando hay rechazo."""
    assert record()["certification"]["status"] == rs.CANDIDATE
    entrada = entry()
    assert ev.successor_status(entrada) == rs.CANDIDATE, "el registro está LIGADO a esta entrada del linaje"
    veredicto = ev.core_lineage_verdict()
    activa = rs.CORE_LINEAGE[-1]
    # La compuerta obedece al registro del miembro ACTIVO, en las dos direcciones, y el activo ya no es ésta.
    assert veredicto["active_core"] == activa.version_id != entrada.version_id
    assert veredicto["active_core_certified"] is (ev.successor_status(activa) == rs.CERTIFIED)
    assert veredicto["ok"] is veredicto["active_core_certified"]
    assert veredicto["failed"] == ([] if veredicto["ok"] else ["active_core_certified"])
    # y las otras tres condiciones SÍ se cumplen: lo que falta o sobra es la certificación, no la reconstrucción
    assert veredicto["historical_closure_verifies"] and veredicto["active_core_in_lineage"]
    assert veredicto["active_core_recomputes"]
    motivo = ev.core_lineage_reason()
    if veredicto["ok"]:
        assert motivo == "", motivo
    else:
        # El motivo nombra la etapa ACTIVA, que desde la apertura de la séptima ya no es ésta: se deriva del linaje en
        # vez de fijarse, porque fijar el nombre de la sexta haría pasar por verde una compuerta de otra etapa.
        assert activa.version_id in motivo and rs.CANDIDATE in motivo
        assert "does not recompute" not in motivo, "el cierre SÍ recalcula: el motivo no puede decir lo contrario"


def test_d2_el_indice_la_lleva_con_la_clase_abierta_y_sin_pin_de_bytes():
    import historical_records as hr
    indice = json.loads((ROOT / "docs" / "revision" / "HISTORICAL_RECORD_INDEX.json").read_text(encoding="utf-8"))
    entrada = indice["records"]["PHASE2_AMENDMENT_6.json"]
    assert entrada["class"] == hr.LINEAGE_RECORD_OPEN
    assert set(entrada) == {"class"}, "sin certificar no lleva pin: certificarse es lo que lo añade"
    assert hr.index_problems() == []


def test_d3_el_registro_dice_lo_que_no_afirma():
    dicho = record()
    assert dicho["amendment"] == "PHASE2_AMENDMENT_6" and dicho["predecessor_amendment"] == "PHASE2_AMENDMENT_5"
    assert dicho["amended"]["core_digest"] == entry().digest
    assert dicho["what_it_adds"]["magnitudes_introduced"] == []
    assert dicho["what_it_adds"]["rule_chosen"] is None
    for texto in ("COMMON_CORE_RUNTIME_AUTHORITY", "MEMBRANE", "clinically validated"):
        assert any(texto in item for item in dicho["not_claimed"]), texto
    assert dicho["invariance"]["executable_additions"] == []


# -- E. el mecanismo: ninguna magnitud nueva ---------------------------------------------------------------------
def test_e1_el_deterioro_de_un_bloqueo_declarado_es_1_por_definicion():
    assert x6.structural_impairment(True) == 1.0 and x6.structural_impairment(False) == 0.0
    assert x6.PROVENANCE["structural_impairment"] == "BY_DEFINITION_NOT_A_CHOSEN_MAGNITUDE"
    # y 0.0 NO significa «conducción intacta»: lo dice la propia función
    assert "NOT" in x6.structural_impairment.__doc__ and "intact" in x6.structural_impairment.__doc__


def test_e2_el_escape_es_del_paciente_y_el_factor_de_gasto_se_LEE_del_nucleo():
    from clinical_core import collapse_architecture as ca
    assert x6.REFERENCE_BLOCK is ca.AVB, "se lee el bloqueo que el núcleo certificado ya declara, no se reescribe"
    propio = x6.rhythm_under_block(block_is_declared=True, declared_escape_bpm=32.0,
                                   rule=x6.DECLARED_BLOCK_GOVERNS)
    assert propio["rhythm"].rate_bpm == 32.0 and propio["escape"]["is_the_patient_own"] is True
    assert propio["rhythm"].output_factor == ca.AVB.output_factor
    sin_declarar = x6.rhythm_under_block(block_is_declared=True, rule=x6.DECLARED_BLOCK_GOVERNS)
    assert sin_declarar["rhythm"].rate_bpm == ca.AVB.rate_bpm
    assert sin_declarar["escape"]["is_the_patient_own"] is False, "y la lectura DICE que no es del paciente"


def test_e3_el_modulo_no_declara_ninguna_constante_numerica_propia():
    """La afirmación «ninguna magnitud» se comprueba sobre la fuente, no se promete en la prosa."""
    import ast
    arbol = ast.parse((ROOT / "clinical_core" / "conduction.py").read_text(encoding="utf-8"))
    numeros = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.Constant) \
                and isinstance(nodo.value.value, (int, float)) and not isinstance(nodo.value.value, bool):
            numeros += [t.id for t in nodo.targets if isinstance(t, ast.Name)]
    assert sorted(numeros) == ["STRUCTURAL_BLOCK_DECLARED", "STRUCTURAL_BLOCK_NOT_DECLARED"], numeros
    # las dos son 1 y 0, que no son calibraciones: son «hay bloqueo» y «no lo hay»
    assert (x6.STRUCTURAL_BLOCK_DECLARED, x6.STRUCTURAL_BLOCK_NOT_DECLARED) == (1.0, 0.0)


def test_e4_una_regla_desconocida_y_un_escape_imposible_fallan_cerrado():
    from clinical_core.state import CoreInvariantError
    with pytest.raises(CoreInvariantError, match="not a conduction block rule"):
        x6.rhythm_under_block(block_is_declared=True, rule="LO_QUE_SEA")
    for malo in (0.0, -5.0):
        with pytest.raises(CoreInvariantError, match="must be positive"):
            x6.escape_rate_bpm(malo)


def test_e5_la_etapa_dice_lo_que_NO_hace_y_la_membrana_esta_entre_eso():
    dicho = a6.statement()
    assert dicho["magnitudes_introduced"] == [] and dicho["calibrated"] is False and dicho["approved"] is False
    no_hace = " ".join(dicho["does_not_do"])
    assert "potassium" in no_hace and "unreconciled" in no_hace
    assert "second-degree" in no_hace and "pacing" in no_hace
    assert dicho["adds"]["reference_block"]["read_from"].startswith("clinical_core/collapse_architecture.py")


# -- F. el plan de retiro de la capa transitoria, medido ---------------------------------------------------------
def test_f1_el_nucleo_y_la_capa_dan_LO_MISMO_en_el_unico_caso_donde_el_estado_se_aplica():
    """El punto 1 del mandato pide un plan CONCRETO de retiro. Esta prueba lo MIDE en vez de creerle al plan.

    Los cuatro casos del banco declaran su propio escape y sólo uno está en bloqueo completo. En ese caso —el único
    donde el estado se aplica— la capa experimental y el núcleo tienen que dar la misma frecuencia sostenida, porque si
    no, retirar la pieza cambiaría la cifra de un paciente y dejaría de ser un retiro para ser una decisión clínica.
    """
    import clinical_cases as cc
    import phase5_families.bradycardia as familia
    import test_phase6_transition_analysis as tr
    from clinical_core import conduction as x6

    acuerdos, en_bloqueo, declaran = 0, 0, 0
    for case_id in familia.CASES:
        variante = next(item for item in cc.FAMILIES[familia.FAMILY]["variants"] if item["id"] == case_id)
        escape = dict(dict(variante.get("engine") or {}).get("bradycardia") or {}).get("escape_rate")
        declara = escape is not None
        declaran += int(declara)
        del_nucleo = x6.rhythm_under_block(block_is_declared=True, declared_escape_bpm=escape,
                                           rule=x6.DECLARED_BLOCK_GOVERNS)["rhythm"]
        # el núcleo usa el escape del PACIENTE, nunca el del testigo
        assert del_nucleo.rate_bpm == float(escape), (case_id, escape, del_nucleo.rate_bpm)
        lectura = familia.conduction_reading(case_id)
        if lectura["conduction_state"] != "complete_block":
            continue
        en_bloqueo += 1
        de_la_capa = familia.sustained_reading(case_id)["sustained_rate_bpm"]
        assert de_la_capa == del_nucleo.rate_bpm, (case_id, de_la_capa, del_nucleo.rate_bpm)
        acuerdos += 1

    medido = tr.CONDUCTION_RETIREMENT["measured_equivalence"]
    assert (len(familia.CASES), declaran, en_bloqueo, acuerdos) == (
        medido["cases_in_the_bank"], medido["cases_declaring_their_own_escape"],
        medido["cases_in_complete_block"], medido["cases_where_layer_and_core_agree_exactly"])
    assert medido["witness_magnitude_used_by_either"] is None


@pytest.mark.real_core_lineage
def test_f2_el_plan_de_retiro_dice_lo_que_el_nucleo_NO_cubre_y_que_hoy_no_se_retira_nada():
    """Un plan que sólo dijera lo que el núcleo cubre haría creer que la capa puede irse entera. No puede."""
    import test_phase6_transition_analysis as tr
    plan = tr.CONDUCTION_RETIREMENT
    assert plan["amendment"] == a6.REVISION
    assert plan["core_module"] in a6.OWN
    no_cubre = " ".join(plan["what_the_core_does_NOT_cover"]).lower()
    for pieza in ("potasio", "membrana", "farmacológico", "calcio", "reserva cronotrópica"):
        assert pieza in no_cubre, pieza
    assert len(plan["retire_in_this_order"]) == 4 and plan["retire_in_this_order"][0].startswith("1. certificar")
    # y lo que lo bloquea HOY es verificable, no una opinión
    import runtime_shadow as rs
    assert ev.successor_status(entry()) == rs.CANDIDATE
    assert ev.core_lineage_ok() is False
    from clinical_core.derived import CoreProfile
    assert CoreProfile().conduction_block_rule is None


def test_f3_la_capa_transitoria_sigue_siendo_transitoria_y_no_la_lee_la_aplicacion():
    """Abrir la enmienda no puede convertir la capa en un camino del tiempo de ejecución hacia el núcleo."""
    import test_phase6_transition_analysis as tr
    import test_shadow_core_isolation as aislamiento
    assert tr.transition_problems() == []
    assert "phase6_mechanisms" in aislamiento.DEVELOPMENT_ONLY_PACKAGES
    assert "phase6_mechanisms" not in aislamiento._reachable(aislamiento.RUNTIME_ROOTS)
