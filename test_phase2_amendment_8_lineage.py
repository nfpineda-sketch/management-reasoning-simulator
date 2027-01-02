"""PHASE2_AMENDMENT_8: que la cascada de entrega de oxígeno al lactato esté bien abierta, no cambie a ningún paciente
y deje el linaje reconstruyendo.

Qué abre esta etapa, y por qué NO es la cadena causal. La medición que la precede
(`test_gi_oxygen_cascade_analysis.py`) encontró que la cadena **entrega → metabolismo → lactato ya existe en el
núcleo certificado y ya se ejecuta sobre el perfil de GI**: `relative_delivery`, `oxygen_demand`,
`effective_oxygen_deficit`, `oxygen_balance`, el canal conservado `D` y `lactate_after_minute` llevan ahí desde el
cierre, y el paciente no tratado de `gi_bleed_57m` mueve las siete cantidades en cada uno de sus sesenta minutos. Lo
que faltaba es otra cosa, y es lo único que esta etapa hace:

1. el **contenido arterial** no tenía lectura canónica —estaba multiplicado DENTRO de `relative_delivery`—, así que el
   núcleo no podía decir si una entrega que cayó lo hizo porque la bomba movió menos sangre o porque la sangre
   llevaba menos oxígeno, que es justo lo que distingue una transfusión de un vasopresor;
2. la **producción** y el **aclaramiento** de lactato no eran legibles por separado —estaban sumados dentro de
   `lactate_after_minute`—;
3. el aclaramiento **no sabe si el paciente puede aclarar**, que es el único defecto estructural: `excess / tau` se
   resta cada minuto con la extracción agotada igual que con la entrega adecuada.

Lo que estas pruebas protegen: que las tres separaciones son el MISMO número que el núcleo ya calculaba, probado
contra su propio valor y en su propia asociación; que la etapa no añade **ningún campo de estado** y no introduce
**ninguna magnitud**; que su campo de perfil está `None` por omisión y **ningún adaptador declara la regla**; que los
dos pacientes de GI dan 61 derivadas y 61 estados IDÉNTICOS a los del árbol de la séptima; y que la séptima
enmienda, las seis anteriores y el cierre histórico siguen reconstruyendo byte a byte a través de esta etapa.

Lo que NO protegen: nada está certificado. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el estado
declarado de una enmienda recién abierta y no un defecto —y además esta etapa se apoya en una predecesora que también
es `CANDIDATE`—. Ninguna magnitud está aprobada, la regla está **definida y no elegida**, el aclaramiento bajo
déficit **no está encendido para nadie** y la severidad de llegada **no está elegida para ningún caso**.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_8 as a8
from clinical_core import oxygen_cascade as x8

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_8.json"


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def entry():
    """La entrada de linaje de ESTA etapa, resuelta POR SU NOMBRE y no por su posición (la razón está escrita en el
    archivo de la sexta: `CORE_LINEAGE[-1]` pasó a nombrar a otra etapa al abrirse la séptima)."""
    found = [member for member in rs.CORE_LINEAGE if member.version_id == "PHASE2_AMENDMENT_8"]
    assert len(found) == 1, [member.version_id for member in rs.CORE_LINEAGE]
    return found[0]


@pytest.fixture
def _eighth_amendment_tree():
    """A8's historical source proofs read its composed tree, not a successor's bytes."""
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        if newest.REVISION != "PHASE2_AMENDMENT_8":
            newest.amendment_8_tree(patch)
        ev.core_lineage_cache_clear()
        yield
        ev.core_lineage_cache_clear()


# -- A. la etapa está abierta y dice lo que es -----------------------------------------------------------------
def test_a1_la_etapa_esta_en_el_linaje_con_su_registro_y_su_predecesora(_eighth_amendment_tree):
    entrada = entry()
    assert entrada.parent == "PHASE2_AMENDMENT_7" and entrada.reversal == "clinical_core.amendment_8"
    assert entrada.record == "docs/revision/PHASE2_AMENDMENT_8.json" and RECORD.exists()
    assert entrada.digest == a8.amended_core_digest_now() == record()["amended"]["core_digest"]


def test_a2_el_estado_se_lee_del_registro_y_dice_candidate(_eighth_amendment_tree):
    """El estado NO es una constante de este archivo: sale del registro, que es lo que la compuerta lee.

    *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El apartado 4 del mandato del 2026-12-31 autorizó la
    certificación técnica de esta etapa y el registro la lleva escrita. Lo que la prueba protege --que el estado salga
    del registro y no de una constante de este archivo-- es idéntico, y queda más estricto: antes exigía tres campos
    vacíos y ahora exige que los tres estén llenos y que sean los de la corrida real, con el digesto del núcleo vivo.
    """
    certification = record()["certification"]
    assert certification["status"] == "CERTIFIED"
    assert certification["certified_core_digest"] == entry().digest == a8.amended_core_digest_now()
    assert len(certification["candidate_head"]) == 40 and certification["ci_run"]
    suite = certification["full_suite"]
    assert suite["failures"] == 0 and suite["errors"] == 0 and suite["tests"] > 0
    assert certification["regressions"]["failed"] == 0
    # El alcance es TÉCNICO, y el registro lo dice: certificar no valida nada clínica ni educativamente.
    assert "TÉCNICA" in str(certification["scope"]) or "TECNICA" in str(certification["scope"])


@pytest.mark.real_core_lineage
def test_a3_la_compuerta_lee_candidate_del_registro_real_y_no_amplia_ninguna_autoridad():
    """Marcada `real_core_lineage` A PROPÓSITO: la vista previa de certificación hace que un `CANDIDATE` se lea como
    `CERTIFIED` en las pruebas sin marcar, y lo que ESTA prueba afirma es el estado REAL de la etapa, no el de la
    vista previa. Sin la marca la prueba mediría la vista previa y no el linaje.

    *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* La etapa quedó certificada. La marca sigue siendo necesaria
    por la razón contraria y la prueba sigue midiendo lo mismo: que la compuerta lee el estado del **registro real**.
    Lo que no cambia, y es la mitad que importa, es que certificar **no amplía ninguna autoridad**:
    `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Se exige además que lo leído coincida con lo escrito en el
    registro, para que la prueba no pueda pasar sobre un estado que el registro no declare."""
    ev.core_lineage_cache_clear()
    assert ev.successor_status(entry()) == rs.CERTIFIED == record()["certification"]["status"]
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False, "certificar no amplía ninguna autoridad"


def test_a4_la_etapa_no_introduce_ninguna_magnitud():
    """Ni una cifra nueva. Las tres separaciones son el MISMO número que el núcleo ya calculaba, y la cuarta pieza
    —la regla de aclaramiento— es una compuerta de 0 ó 1 sobre un término que ya existía."""
    assert record()["magnitudes_introduced"] == []
    assert a8.statement()["adds"]["state_fields_added"] == []
    # y se comprueba sobre la FUENTE, sin importarla: ningún literal de punto flotante nuevo en la física de la etapa.
    import ast
    arbol = ast.parse((ROOT / "clinical_core" / "oxygen_cascade.py").read_text(encoding="utf-8"))
    numeros = {nodo.value for nodo in ast.walk(arbol)
               if isinstance(nodo, ast.Constant) and isinstance(nodo.value, float)}
    assert numeros <= {0.0, 1.0}, f"la física de esta etapa sólo puede llevar 0.0 y 1.0, y lleva {sorted(numeros)}"



def test_a5_la_etapa_no_anade_ningun_campo_de_estado():
    """La deuda acumulada ya era el ÚNICO canal conservado de esta cascada y sigue siéndolo: `D`. Todo lo demás es
    función del estado, y el mandato prohíbe expresamente duplicar una cantidad que ya se calcula canónicamente."""
    from clinical_core.state import AuxiliaryState, CoreState
    assert record()["what_it_adds"]["state_fields_added"] == []
    assert "D" in CoreState.__dataclass_fields__
    for nombre in ("oxygen_delivery", "oxygen_debt", "extraction_used", "extraction_reserve", "effective_deficit",
                   "reversible_burden", "arterial_content", "lactate_production", "lactate_clearance"):
        assert nombre not in AuxiliaryState.__dataclass_fields__, f"{nombre} no se duplica en el estado auxiliar"
        assert nombre not in CoreState.__dataclass_fields__, f"{nombre} no se duplica en el estado"
    assert x8.CONSERVED_QUANTITIES == ("accumulated_debt",)


def test_a6_el_campo_nuevo_esta_apagado_por_omision_y_ningun_adaptador_declara_la_regla():
    import runtime_shadow_families as rsf
    from clinical_core.derived import CoreProfile
    assert x8.NEW_PROFILE_FIELDS == ("lactate_clearance_adequacy_rule",)
    assert CoreProfile().lactate_clearance_adequacy_rule is None
    assert record()["rule_chosen"] is None and record()["what_it_adds"]["default"] is None
    for nombre, adaptador in rsf.ADAPTERS.items():
        for punto in (rsf.COMMITTED,):
            perfil = adaptador.profile(punto)
            assert perfil.lactate_clearance_adequacy_rule is None, \
                f"{nombre} declara la regla, y qué familia la declara es una decisión docente pendiente"


# -- B. las tres separaciones son el mismo número que el núcleo ya calculaba ------------------------------------
def test_b1_la_identidad_se_cumple_en_cada_minuto_de_cada_escenario_de_los_dos_pacientes():
    """Sin tolerancia y sin excepciones: 2 casos x 10 escenarios x cada minuto. Lo que se compara es el valor del
    NÚCLEO contra el reconstruido desde las piezas separadas, en la asociación en que el núcleo lo forma."""
    from clinical_core import shadow
    problemas, estados = [], 0
    for variante in shadow.VARIANTS:
        for escenario in sorted(shadow.SCENARIOS):
            trayectoria = shadow.run_shadow(variante, escenario).core
            anclas, perfil = trayectoria.anchors, trayectoria.profile
            for estado in trayectoria.states:
                estados += 1
                problemas += [(variante, escenario, estado.minute, p)
                              for p in x8.identity_problems(estado, anclas, perfil)]
    assert estados >= 1000, f"la medición tiene que cubrir la familia entera, y cubrió {estados} estados"
    assert problemas == [], problemas[:5]


def test_b2_el_control_negativo_muerde_la_identidad():
    """Si la identidad no mordiera, el verde de arriba no diría nada. Se mueve UNA pieza y tiene que delatarse."""
    import dataclasses
    from clinical_core import shadow
    trayectoria = shadow.run_shadow("gi_bleed_57m", "untreated_60").core
    estado = trayectoria.states[30]
    anclas, perfil = trayectoria.anchors, trayectoria.profile
    assert x8.identity_problems(estado, anclas, perfil) == []
    # El control negativo tiene que mover UN SOLO lado. Cambiar la hemoglobina del estado mueve los dos —la lectura
    # separada y la derivada del núcleo salen del mismo estado—, así que la identidad seguiría cumpliéndose y el
    # control no diría nada: medido antes de escribirlo.
    desde_el_mismo_estado = dataclasses.replace(estado, hb=estado.hb * 1.05)
    assert x8.identity_problems(desde_el_mismo_estado, anclas, perfil) == [], \
        "mover el estado entero mueve los dos lados: por eso el control negativo mueve la DERIVADA del núcleo"
    from clinical_core import derived as dv
    otra_derivada = dv.derive(trayectoria.states[45], anclas, perfil)
    assert x8.identity_problems(estado, anclas, perfil, derived=otra_derivada) != [], \
        "darle al minuto 30 la entrega que el núcleo calculó para el 45 tiene que romper la identidad"


def test_b3_la_regla_de_aclaramiento_falla_cerrado_ante_una_regla_que_no_lee():
    assert x8.clearance_factor(0.0, None) == 1.0 and x8.clearance_factor(0.5, None) == 1.0
    assert x8.clearance_factor(0.5, x8.ADEQUACY_GATES_CLEARANCE) == 0.0
    assert x8.clearance_factor(0.0, x8.ADEQUACY_GATES_CLEARANCE) == 1.0
    with pytest.raises(ValueError):
        x8.clearance_factor(0.5, "UNA_REGLA_QUE_NADIE_DECLARO")


def test_b4_la_demanda_de_llegada_esta_identificada_y_las_otras_tres_no():
    """La segunda decisión delegada, resuelta MIDIENDO: la banda de la demanda de la propia familia es degenerada
    —inferior == medio == superior == 1,0— en los dos casos, fundada en cuatro hechos citados del repositorio, así
    que la demanda está IDENTIFICADA y vale justo el valor neutro. Las otras tres siguen siendo una región."""
    assert x8.IDENTIFIED_AT_ARRIVAL == ("metabolic_demand_baseline",)
    assert set(x8.REGION_AT_ARRIVAL) == {"arrival_delivery_ratio", "arrival_oxygen_debt", "arrival_lactate_excess"}
    sin_identificar = x8.arrival_inputs_not_identified()
    assert set(sin_identificar) == set(x8.REGION_AT_ARRIVAL)
    from clinical_core import gi_reference as gr
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        banda = gr.demand_band(case_id)
        assert banda.lower == banda.midpoint == banda.upper == 1.0, (case_id, banda)


# -- C. la invariancia, medida sobre pacientes ------------------------------------------------------------------
def test_c1_el_curso_de_los_dos_pacientes_es_IDENTICO_al_del_arbol_sin_esta_etapa():
    """La invariancia MEDIDA, no declarada, y por el camino que no puede ser una tautología: los dos pacientes de la
    familia migrada se corren sesenta minutos sobre el árbol VIVO y sobre el árbol tal como lo dejó la SÉPTIMA
    —donde este campo no existe— y las dos series tienen que ser la misma, fila por fila.

    LO QUE SÍ CAMBIA, y se declara en vez de esconderse: el **digesto** de la trayectoria, porque cubre el PERFIL y el
    perfil ganó un campo. No es el curso: los 61 estados y las 61 derivadas de cada paciente son idénticos. La prueba
    exige las dos cosas —que el curso no cambie Y que el digesto sí—, por la razón que la sexta dejó escrita: un
    digesto que no se moviera significaría que no cubre la forma del perfil.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration
    from clinical_core import tone_domain as x1
    from clinical_core.derived import CoreProfile

    def curso():
        adaptador = rsf.ADAPTERS["gi_bleed"].witness("CENTER_REFERENCE")
        salida = []
        for case_id in adaptador.cases:
            trayectoria = integration.run(adaptador.anchors(case_id, rsf.COMMITTED), (), 60,
                                          adaptador.profile(rsf.COMMITTED))
            salida.append({"case_id": case_id, "digest": trayectoria.digest(),
                           "derived": [str(fila) for fila in trayectoria.derived()],
                           "states": [str(fila) for fila in trayectoria.states]})
        return salida

    vivo = curso()
    patcher = x1._Patcher()
    try:
        a8.amendment_7_tree(patcher)
        assert "lactate_clearance_adequacy_rule" not in CoreProfile.__dataclass_fields__, \
            "bajo el árbol de la séptima el campo de esta etapa no existe: por eso la comparación mide algo"
        sin_la_etapa = curso()
    finally:
        patcher.restore()
    assert "lactate_clearance_adequacy_rule" in CoreProfile.__dataclass_fields__, "y la vista se restauró"

    assert [fila["case_id"] for fila in vivo] == ["gi_bleed_57m", "gi_bleed_72f"]
    for con, sin in zip(vivo, sin_la_etapa):
        assert len(con["derived"]) == len(con["states"]) == 61, (con["case_id"], len(con["derived"]))
        assert con["derived"] == sin["derived"], f'{con["case_id"]}: el curso observable cambió'
        assert con["states"] == sin["states"], f'{con["case_id"]}: el estado interno cambió'
        assert con["digest"] != sin["digest"], \
            f'{con["case_id"]}: el digesto NO se movió, así que no cubre la forma del perfil'


def test_c2_la_etapa_es_inerte_ningun_modulo_del_nucleo_la_importa():
    """La física de esta etapa es una LECTURA: nada del paquete la llama, así que no puede mover a nadie. Se mide
    sobre la fuente, sin importar los módulos."""
    import ast
    sospechosos = []
    for ruta in sorted((ROOT / "clinical_core").rglob("*.py")):
        relativa = ruta.relative_to(ROOT).as_posix()
        if relativa in a8.OWN:
            continue
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ImportFrom) and "oxygen_cascade" in (nodo.module or ""):
                sospechosos.append(relativa)
            if isinstance(nodo, ast.ImportFrom) and nodo.module in (None, "", "clinical_core", "."):
                if any(alias.name == "oxygen_cascade" for alias in nodo.names):
                    sospechosos.append(relativa)
            if isinstance(nodo, ast.Import) and any("oxygen_cascade" in alias.name for alias in nodo.names):
                sospechosos.append(relativa)
    assert sospechosos == [], f"estos módulos del núcleo importan la física de la etapa: {sorted(set(sospechosos))}"


# -- D. el linaje sigue reconstruyendo --------------------------------------------------------------------------
def test_d1_la_septima_se_reconstruye_byte_a_byte_y_su_digesto_recomputa(_eighth_amendment_tree):
    assert all(a8.proofs().values()), a8.proofs()
    assert a8.amendment_7_digest_now() == a8.AMENDMENT_7_DIGEST
    dicho = a8.amendment_7_verifies()
    assert dicho["verifies"] is True and dicho["member"] == "PHASE2_AMENDMENT_7"


def test_d2_el_cierre_y_las_seis_anteriores_recomputan_a_traves_de_esta_etapa(_eighth_amendment_tree):
    cierre = a8.historical_closure_verifies()
    assert cierre["reversal_proven"] and cierre["closure_digest_recomputes"] and cierre["common_untouched"]
    assert a8.historical_closure_digest_now() == rs.PHASE2_DIGEST
    assert a8.amendment_6_digest_now() == a8.AMENDMENT_6_DIGEST
    assert a8.amendment_5_digest_now() == a8.AMENDMENT_5_DIGEST
    assert a8.amendment_4_digest_now() == a8.AMENDMENT_4_DIGEST
    assert a8.amendment_3_digest_now() == a8.AMENDMENT_3_DIGEST
    assert a8.amendment_2_digest_now() == a8.AMENDMENT_2_DIGEST
    assert a8.amendment_1_verifies()["digest_recomputes"] is True


def test_d3_cada_archivo_declarado_se_revierte_byte_a_byte_y_vuelve_a_su_texto_vivo(_eighth_amendment_tree):
    """Las dos direcciones: el texto revertido es EXACTAMENTE el de la séptima, y el vivo vuelve intacto."""
    import hashlib
    for relativa, esperado in sorted(a8.CORE_AT_AMENDMENT_7_PHYSICS.items()):
        revertido = a8.a7_text(relativa)
        assert hashlib.sha256(revertido.encode("utf-8")).hexdigest() == esperado, relativa
        vivo = a8._live(relativa)
        assert vivo != revertido, f"{relativa}: si fueran iguales la etapa no habría insertado nada ahí"
        assert a8._live(relativa) == vivo, f"{relativa}: leer el revertido no tocó el archivo vivo"


def test_d4_control_negativo_alterar_una_fuente_del_nucleo_sigue_siendo_detectable(_eighth_amendment_tree):
    """Si la reconstrucción no mordiera, los verdes de arriba no dirían nada."""
    import hashlib
    relativa = "clinical_core/derived.py"
    assert a8.proofs()[relativa] is True
    # Se mide sobre el TEXTO, que es lo que `proved` compara, y no sobre una tabla sustituida: `proofs` lee la tabla
    # del módulo en el momento de llamarse, así que sustituirla delataría el control negativo sólo si `proofs` la
    # releyera — y lo que se quiere comprobar es que la COMPARACIÓN muerde.
    revertido = a8.a7_text(relativa)
    assert hashlib.sha256(revertido.encode("utf-8")).hexdigest() == a8.CORE_AT_AMENDMENT_7_PHYSICS[relativa]
    torcido = revertido.replace("def oxygen_demand(", "def oxygen_demand_TORCIDO(", 1)
    assert torcido != revertido, "la fuente de la séptima tiene que contener esa función"
    assert hashlib.sha256(torcido.encode("utf-8")).hexdigest() != a8.CORE_AT_AMENDMENT_7_PHYSICS[relativa], \
        "cambiar un solo nombre de la fuente revertida tiene que mover su digesto"
    assert a8.proofs()[relativa] is True, "y el archivo vivo sigue intacto"


def test_d5_verificar_el_linaje_no_escribe_nada_en_el_nucleo(_eighth_amendment_tree):
    import hashlib
    antes = {ruta: hashlib.sha256(ruta.read_bytes()).hexdigest()
             for ruta in sorted((ROOT / "clinical_core").rglob("*.py"))}
    a8.amendment_7_verifies()
    a8.historical_closure_verifies()
    a8.amendment_1_verifies()
    despues = {ruta: hashlib.sha256(ruta.read_bytes()).hexdigest()
               for ruta in sorted((ROOT / "clinical_core").rglob("*.py"))}
    assert antes == despues, [ruta.name for ruta in antes if antes[ruta] != despues.get(ruta)]


# -- E. el registro dice lo que la etapa declara ------------------------------------------------------------------
def test_e1_el_registro_no_reclama_nada_que_la_etapa_no_haga(_eighth_amendment_tree):
    guardado = record()
    assert guardado["amendment"] == "PHASE2_AMENDMENT_8"
    assert guardado["predecessor_amendment"] == "PHASE2_AMENDMENT_7"
    assert guardado["amended"]["clinical_core_modules"] == len(a8.live_core_sources()) == 156
    from test_core_stage import own_of_stages_after
    expected_own = tuple(guardado["amended"]["added_sources"])
    assert tuple(a8.OWN[:len(expected_own)]) == expected_own
    assert tuple(a8.OWN[len(expected_own):]) == own_of_stages_after("PHASE2_AMENDMENT_8")
    assert sorted(guardado["amended"]["changed_sources"]) == sorted(a8.REVERSAL)
    assert guardado["reversal_proved"] == a8.proofs() and all(guardado["reversal_proved"].values())
    for no_reclamado in ("certificacion tecnica", "validacion clinica", "validacion educativa", "magnitud aprobada"):
        assert no_reclamado in guardado["not_claimed"]
    assert guardado["historical_closure"]["phase2_digest"] == rs.PHASE2_DIGEST
    assert all(guardado["invariance"][f"PHASE2_AMENDMENT_{n}"] for n in range(1, 8))


def test_e2_el_registro_esta_indexado_y_el_indice_no_tiene_problemas():
    import historical_records as hr
    indice = hr.load_index(ROOT)
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* La entrada abierta se **cerró** al certificarse la etapa,
    # que es para lo que `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` existe: un registro de linaje no lleva huella mientras
    # su bloque de certificación pueda cambiar. Lo que la prueba protege --que el registro esté indexado y que el
    # índice no tenga problemas-- es idéntico, y queda más estricto: ahora se exige la clase cerrada Y que la huella
    # indexada sea la del archivo que hay en disco.
    import hashlib
    assert "PHASE2_AMENDMENT_8.json" in indice["records"]
    entrada_indice = indice["records"]["PHASE2_AMENDMENT_8.json"]
    assert entrada_indice["class"] == "LINEAGE_RECORD"
    bytes_en_disco = (ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_8.json").read_bytes()
    assert entrada_indice["file_sha256"] == hashlib.sha256(bytes_en_disco).hexdigest()
    assert hr.index_problems(ROOT) == []


def test_e3_las_tres_concesiones_se_religaron_por_linaje_puro():
    """Abrir la enmienda DETIENE la autoridad viva de desarrollo de presión de GI, porque la compuerta exige un
    miembro certificado. Las concesiones se re-ligan, y re-ligar es crear una VERSIÓN nueva: ningún cuerpo anterior
    se edita, la condición `certified` no se toca y nada de lo concedido se ensancha."""
    import runtime_authority_pair as pair
    import runtime_ne_grant as ne
    import runtime_pressure_grant as pg
    digesto = entry().digest
    pressure = pg.registered_grant("GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14")
    norepinephrine = ne.registered_grant("GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12")
    assert dict(pressure["core_lineage"]) == {"version_id": "PHASE2_AMENDMENT_8", "digest": digesto}
    assert pressure["lineage_rebind"]["kind"] == "LINEAGE_REBIND_ONLY"
    assert pressure["lineage_rebind"]["new_authority"] is False
    assert pressure["lineage_rebind"]["new_calibration"] is False
    assert dict(norepinephrine["core_lineage"]) == {"version_id": "PHASE2_AMENDMENT_8", "digest": digesto}
    assert norepinephrine["lineage_rebind"]["kind"] == "PURE_LINEAGE_REBIND"
    assert norepinephrine["lineage_rebind"]["widens_what_is_granted"] is False
    assert ("PHASE2_AMENDMENT_8", digesto) in pair.REBOUND_CORES
    # y las versiones anteriores siguen registradas, sin mutar
    assert dict(pg.registered_grant("GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V13")["core_lineage"]) == {
        "version_id": "PHASE2_AMENDMENT_7", "digest": a8.AMENDMENT_7_DIGEST}
    assert dict(ne.registered_grant("GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V11")["core_lineage"]) == {
        "version_id": "PHASE2_AMENDMENT_7", "digest": a8.AMENDMENT_7_DIGEST}


def test_e4_la_etapa_declara_lo_que_no_hace():
    dicho = x8.what_this_stage_does_not_do()
    assert len(dicho) >= 5 and all(isinstance(linea, str) and linea for linea in dicho.values())
    assert record()["does_not_do"] == dict(dicho)
