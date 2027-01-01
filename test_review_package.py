"""P13-RP · Las guardas del paquete único de revisión clínica humana, y el constructor de su registro sellado.

El constructor vive en el arnés, igual que el de P10-TP, para que el paquete sea una capa de SÓLO LECTURA sin ninguna
herramienta de escritura dentro. ``write_package()`` es una herramienta: ninguna prueba la llama.

Qué protegen estas guardas, en orden de importancia:

* que el documento del repositorio sea **exactamente** lo que su generador produce, byte a byte;
* que **ninguna revisión humana** aparezca registrada aquí, porque ninguna ha ocurrido;
* que el puente nombre sólo decisiones que el registro único clasifica, y que nadie lo amplíe en silencio;
* que el orden sea reproducible y **no** un puntaje;
* que el falso positivo del control de la fuente **no** se propague (``TD-860``), con su control positivo;
* que esta capa no alcance ``clinical_core`` ni ninguna autoridad por ningún camino.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import historical_records as hr
import review_package as rp
from review_package import measure, render
from trajectory_package import census, groups as tp_groups

ROOT = Path(__file__).resolve().parent
VERSION = "P13-RP-TESTS"

#: Lo que el paquete declara de sí mismo y que entra en la huella de su registro.
LIMITATIONS = (
    {"id": "NO_FACULTY_HAS_REVIEWED_ANY_OF_THESE",
     "text": "Ninguna persona docente ha revisado ninguna de las trayectorias que este paquete reúne. El paquete las deja "
             "preparadas; no las valida, y nada de lo que contiene está validado clínicamente."},
    {"id": "PACKAGING_IS_NOT_CERTIFYING",
     "text": "Reunir trayectorias en un paquete no certifica ningún núcleo, no aprueba ninguna magnitud y no amplía "
             "ninguna autoridad: COMMON_CORE_RUNTIME_AUTHORITY sigue en False."},
    {"id": "THE_BRIDGE_IS_PROPOSED_NOT_DECIDED",
     "text": "Qué rasgo medible pide cada decisión es el único juicio que esta capa aporta, y está declarado como "
             "PROPOSED_NOT_DECIDED: ninguna persona docente lo ha confirmado."},
    {"id": "THE_ORDER_IS_NOT_A_SCORE",
     "text": "El orden de desbloqueo sale de una regla lexicográfica sobre cantidades medidas y mostradas una por una. "
             "No es un puntaje, no es un ranking de calidad clínica y no juzga ninguna trayectoria."},
    {"id": "TONIGHTS_MEASUREMENTS_ARE_CITED_NOT_REMEASURED",
     "text": "Las dos mediciones de esta jornada que el paquete cita las hizo otra línea de trabajo y esta capa no las "
             "volvió a medir: van con su fuente y con verified_by_this_layer en False."},
)


# ---------------------------------------------------------------------------------------------------------------------
# a) El documento es el de su generador
# ---------------------------------------------------------------------------------------------------------------------
def test_a1_documento_byte_a_byte():
    assert rp.DOCUMENTO.read_text(encoding="utf-8") == render.render_all()


def test_a2_render_all_no_escribe():
    before = rp.DOCUMENTO.read_text(encoding="utf-8")
    render.render_all()
    assert rp.DOCUMENTO.read_text(encoding="utf-8") == before


def test_a3_el_documento_declara_lo_que_el_paquete_afirma():
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    assert rp.STATEMENT in text
    assert "COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`" in text


# ---------------------------------------------------------------------------------------------------------------------
# b) Ninguna revisión humana aparece como hecha
# ---------------------------------------------------------------------------------------------------------------------
def test_b1_ninguna_firma_ni_veredicto_inventado():
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    assert "Ninguna persona docente ha revisado ninguna de estas trayectorias" in text
    for word in ("Firmado por", "Firma del revisor", "Revisión completada", "ACCEPT_WITH_LIMITATION 20",
                 "veredicto humano de este paquete"):
        assert word not in text, f"el documento no puede afirmar {word!r}"


def test_b2_los_grupos_del_paquete_no_llevan_veredicto():
    for group in measure.groups_awaiting_review():
        entry = [part for part in census.sets() if part["file"] == group["file"]][0]
        assert entry["human_review"] == [], f"{group['file']} ya lleva un veredicto humano y no espera revisión"


def test_b3_los_veredictos_existentes_conservan_su_no_verificado():
    """ADAPTADA el 2026-12-31 (`TD-2406`), e INVERTIDA donde medía algo que dejó de ser cierto.

    Antes afirmaba `len(not_verified) == 4` sobre los grupos vivos ya juzgados. El 2026-12-31 el conjunto
    multiescenario del tono ganó un sucesor sellado, así que su representación juzgada quedó **superada** y
    `already_judged()` --que por contrato sólo nombra los grupos VIVOS-- bajó de 5 filas a 4, y de 4 con limitación
    declarada a 3. El literal no describía un defecto: describía el árbol de antes.

    Lo que protege sigue siendo lo mismo, y ahora en los dos sentidos: **nada se borra** --los cinco registros humanos
    conservan íntegra su lista de lo no verificado, el superado incluido-- y **nada se presenta como verificado** --cada
    limitación de cada grupo vivo aparece en el documento, verbatim--. Se añade el control positivo que faltaba: la única
    fila con la lista vacía la tiene vacía porque su propio registro no declara ninguna, no porque la lectura la pierda.
    """
    judged = measure.already_judged()
    assert judged, "el paquete debe nombrar los veredictos que ya existen"
    # 1. Nada se borra: los registros humanos del censo conservan su lista, estén vivos o superados.
    todos = {review["record"]: list(review.get("not_verified") or ()) for review in census.human_reviews()}
    assert len(todos) == 5 and sum(1 for parts in todos.values() if parts) == 4, todos
    assert todos["PHASE3_HUMAN_COMMON_TONE_MULTIFAMILY_REVIEW.json"],         "el veredicto del conjunto superado conserva lo que declaró no verificado, aunque su grupo ya no esté vivo"
    # 2. Los grupos VIVOS son los que `already_judged` nombra, y ninguno pierde ni una línea de su registro.
    vivos = {entry["file"] for entry in census.sets()} - set(census.superseded_files())
    assert {row["file"] for row in judged} <= vivos
    for row in judged:
        assert row["not_verified"] == todos[row["record"]], row["record"]
    not_verified = [row for row in judged if row["not_verified"]]
    assert len(not_verified) == 3 and len(judged) == 4
    # 3. Control positivo de la lista vacía: es la palabra del registro, no una pérdida de la lectura.
    vacias = [row["record"] for row in judged if not row["not_verified"]]
    assert vacias == ["PHASE3_FIRST_HUMAN_FACULTY_REVIEW.json"], vacias
    assert todos[vacias[0]] == []
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    for row in not_verified:
        assert row["record"] in text
        for part in row["not_verified"]:
            assert part in text, f"el documento borra una limitación declarada de {row['record']}"


# ---------------------------------------------------------------------------------------------------------------------
# c) El puente, y que nadie lo amplíe en silencio
# ---------------------------------------------------------------------------------------------------------------------
def _classification() -> dict:
    import test_decision_reconciliation_successor_analysis as reconciliation
    return reconciliation.clasificacion_sucesora()


def test_c1_el_puente_solo_nombra_decisiones_clasificadas():
    classification = _classification()
    for name in measure.bridge():
        assert name in classification, f"el puente nombra una decisión que el registro único no clasifica: {name}"


def test_c2_el_puente_heredado_sigue_siendo_valido():
    assert tp_groups.bridge_problems(_classification()) == []


def test_c3_cada_puente_declara_su_estado_de_enlace():
    for name, entry in measure.bridge().items():
        assert entry["link"] in ("PROPOSED_NOT_DECIDED", "DECLARED_BY_THE_REGISTRY_ITSELF"), name
        for feature in entry.get("asks_for") or ():
            assert feature in tp_groups.FEATURES or feature in rp.FEATURES_EXTRA, f"{name}: rasgo no declarado {feature}"


def test_c4_el_orden_de_recorrido_cubre_el_puente_entero():
    assert sorted(measure.bridge_order()) == sorted(measure.bridge())
    assert len(set(measure.bridge_order())) == len(measure.bridge_order())


def test_c5_el_alcance_declarado_nombra_archivos_que_existen():
    for name, scope in rp.BRIDGE_SCOPE.items():
        assert name in measure.bridge()
        for file_name in scope["files"]:
            assert (census.REVISION / file_name).exists(), f"{name} acota a un archivo que no existe: {file_name}"
        assert scope["why"]


def test_c6_una_decision_sin_rasgo_no_se_atribuye_fuera_de_su_alcance():
    """`M-4` nombra ella misma las 18 del opioide: no puede informar los otros dos grupos."""
    for group in measure.groups_awaiting_review():
        decision = [part for part in group["decisions"] if part["decision"] == "M-4"][0]
        if group["file"] == "PHASE4_OPIOID_REVIEW_SET.json":
            assert decision["informs"] and decision["carried_by"] == 18
        else:
            assert not decision["informs"] and decision["why_it_does_not_inform"]


# ---------------------------------------------------------------------------------------------------------------------
# d) El orden: reproducible, y no un puntaje
# ---------------------------------------------------------------------------------------------------------------------
def test_d1_el_orden_es_reproducible():
    first = [group["set_id"] for group in measure.groups_awaiting_review()]
    second = [group["set_id"] for group in measure.groups_awaiting_review()]
    assert first == second


def test_d2_el_orden_es_el_que_la_regla_declara():
    groups = measure.groups_awaiting_review()
    assert [group["set_id"] for group in groups] == [group["set_id"] for group in rp.order_of(groups)]
    assert [name for name, _, _ in rp.ORDER_RULE] == ["revisable_hoy", "decisiones_que_informaria",
                                                      "compuertas_aguas_abajo", "trayectorias_sin_veredicto", "set_id"]


def test_d3_el_orden_no_suma_ni_pondera():
    """Ninguna cantidad se convierte en un número único: cambiar sólo la última cantidad no reordena lo anterior."""
    rows = [{"revisable_hoy": True, "decisiones_que_informaria": 1, "compuertas_aguas_abajo": 0,
             "trayectorias_sin_veredicto": 1, "set_id": "A"},
            {"revisable_hoy": False, "decisiones_que_informaria": 99, "compuertas_aguas_abajo": 99,
             "trayectorias_sin_veredicto": 99, "set_id": "B"}]
    assert [row["set_id"] for row in rp.order_of(rows)] == ["A", "B"], "lo abrible hoy va primero aunque todo lo demás sea mayor"


def test_d4_el_grupo_abrible_hoy_va_primero():
    groups = measure.groups_awaiting_review()
    reviewable = [index for index, group in enumerate(groups) if group["revisable_hoy"]]
    blocked = [index for index, group in enumerate(groups) if not group["revisable_hoy"]]
    assert not reviewable or not blocked or max(reviewable) < min(blocked)


# ---------------------------------------------------------------------------------------------------------------------
# e) El control de la fuente: el falso positivo no se propaga (TD-860)
# ---------------------------------------------------------------------------------------------------------------------
def test_e1_el_falso_positivo_existe_en_la_capa_reutilizada():
    """Se mide, no se supone: la heurística de texto da PRESENTE en las veinte trayectorias de la etapa 3B."""
    record = json.loads((census.REVISION / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json").read_text(encoding="utf-8"))
    inherited = [item for item in record["items"]
                 if "DEFINITIVE_SOURCE_CONTROL" in tp_groups.features_of(item, {})["present"]]
    assert len(inherited) == 20


def test_e2_esta_capa_no_lo_propaga():
    record = json.loads((census.REVISION / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json").read_text(encoding="utf-8"))
    for item in record["items"]:
        control = measure.source_control_of(item)
        assert control["present"] is False
        assert control["denied_by"], item.get("scenario_id")
        assert control["text_heuristic_of_the_reused_layer"] is True


def test_e3_control_positivo_una_trayectoria_que_si_lo_muestra():
    """Si la medición no distinguiera, no diría nada: un ítem con hemostasia ejecutada y sin negación sale PRESENTE."""
    item = {"purpose": "Endoscopic haemostasis achieved.", "title": "Source controlled",
            "timeline": [{"action": "Endoscopic band ligation of the varix.", "executed": True, "intervention": True}]}
    assert measure.source_control_of(item)["present"] is True


def test_e4_control_negativo_una_hemostasia_que_no_se_ejecuto():
    item = {"purpose": "Endoscopy requested.", "title": "Requested",
            "timeline": [{"action": "Endoscopic band ligation of the varix.", "executed": False, "intervention": True}]}
    assert measure.source_control_of(item)["present"] is False


def test_e5_ninguna_decision_de_control_de_fuente_queda_informada():
    for group in measure.groups_awaiting_review():
        decision = [part for part in group["decisions"] if part["decision"] == "C-D17"][0]
        assert not decision["informs"]


# ---------------------------------------------------------------------------------------------------------------------
# f) Lo medido, trayectoria por trayectoria
# ---------------------------------------------------------------------------------------------------------------------
def test_f1_cada_trayectoria_trae_las_ocho_piezas_o_dice_que_el_registro_no_las_trae():
    for group in measure.dossiers():
        for trajectory in group["trajectories"]:
            assert trajectory["trajectory_id"]
            assert isinstance(trajectory["arrival"], dict)
            assert isinstance(trajectory["interventions"], list)
            assert isinstance(trajectory["chronology"], list)
            assert isinstance(trajectory["response"]["courses"], dict)
            assert isinstance(trajectory["features"]["present"], list)
            assert isinstance(group["cannot_conclude_by_trajectory"][trajectory["trajectory_id"]], list)


def test_f2_los_identificadores_no_se_repiten_dentro_de_un_grupo():
    for group in measure.groups_awaiting_review():
        ids = [trajectory["trajectory_id"] for trajectory in group["trajectories"]]
        assert len(ids) == len(set(ids)), group["set_id"]


def test_f3_el_recuento_del_paquete_cuadra_con_el_censo():
    resumen = measure.summary()
    assert resumen["trajectories_awaiting_review"] == resumen["census"]["without_a_human_verdict"]


def test_f4_los_pasos_no_alcanzados_se_leen():
    """El censo estringa el diccionario entero; esta capa le entrega la ORDEN, de modo que el texto reutilizado se lee."""
    group = [part for part in measure.dossiers() if "3B" in part["set_id"]][0]
    reasons = [reason for reason in group["uncertainty"]["cannot_conclude"]
               if reason["id"] == "A_STEP_OF_THE_PLAN_NEVER_OCCURRED"]
    assert reasons and "{'n':" not in reasons[0]["text"]


def test_f5_las_limitaciones_llevan_su_texto_y_no_solo_su_nombre():
    for group in measure.dossiers():
        for limitation in group["uncertainty"]["limitations"]:
            assert limitation["id"]
            assert limitation["text"], f"{group['set_id']}: {limitation['id']} sin texto"


# ---------------------------------------------------------------------------------------------------------------------
# g) Aislamiento: esta capa no alcanza el núcleo ni ninguna autoridad
# ---------------------------------------------------------------------------------------------------------------------
FORBIDDEN = ("clinical_core", "family_engine", "family_parser", "active_order_context", "runtime_authority",
             "runtime_ne_authority", "runtime_pressure", "runtime_tone_support", "runtime_shadow", "candidate_lab",
             "streamlit", "clinical_cases", "cognitive_generator")


def _imports(path: Path) -> set:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_g1_el_paquete_no_importa_el_nucleo_ni_la_autoridad():
    for path in sorted((ROOT / "review_package").glob("*.py")):
        names = _imports(path)
        for forbidden in FORBIDDEN:
            assert forbidden not in names, f"{path.name} importa {forbidden}"


def test_g2_ninguna_pantalla_importa_este_paquete():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "review_package" not in app


def test_g3_el_paquete_es_un_directorio_y_no_mueve_el_censo_de_modulos_raiz():
    """Lo que esta guarda protege es la afirmación de ESTE paquete, no una cifra compartida.

    El censo cuenta los ``*.py`` de la raíz que no empiezan por ``test_``. Fijar su total aquí pondría roja esta prueba
    cada vez que otra línea añade un módulo, que no es lo que este paquete afirma. Lo que afirma —y lo que se
    comprueba— es que **no aporta ninguno**: su código vive en un directorio y su arnés empieza por ``test_``. El total
    medido el 2026-12-30 era **370**, y va en el informe, no en un `assert` que no es suyo.
    """
    import test_physiology_provenance as provenance
    counted = sorted(path.name for path in ROOT.glob("*.py") if not path.name.startswith("test_"))
    assert provenance.reader_census()["application_root_modules"] == len(counted)
    assert [name for name in counted if name.startswith("review_package")] == []
    assert (ROOT / "review_package").is_dir() and not (ROOT / "review_package.py").exists()
    assert Path(__file__).name.startswith("test_")


def test_g4_el_documento_no_copia_el_estado_de_ninguna_compuerta():
    """Un valor copiado se desfasa: el documento dice DÓNDE se lee, nunca cuánto vale."""
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    for gate in rp.GATES:
        assert gate["where"] in text
    assert "docs/revision/PHASE2_AMENDMENT_7.json · certification.status" in text


def test_g5_las_compuertas_se_leen_sin_importar_nada():
    read = rp.gates()
    assert read["read_on_demand"] is True
    assert [gate["id"] for gate in read["gates"]] == [gate["id"] for gate in rp.GATES]
    lineage = [gate for gate in read["gates"] if gate["id"] == "ACTIVE_CORE_IS_A_CERTIFIED_MEMBER_OF_THE_LINEAGE"][0]
    assert "PHASE2_AMENDMENT_7.json" in lineage["value_now"]


# ---------------------------------------------------------------------------------------------------------------------
# h) Lo que esta jornada cita y no volvió a medir
# ---------------------------------------------------------------------------------------------------------------------
def test_h1_las_mediciones_citadas_declaran_que_no_son_propias():
    assert rp.MEASURED_TONIGHT
    for part in rp.MEASURED_TONIGHT:
        assert part["verified_by_this_layer"] is False
        assert part["source"]
        assert part["what_it_changes"]


def test_h2_el_documento_las_cita_como_ajenas():
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    for part in rp.MEASURED_TONIGHT:
        assert part["id"] in text
    assert "esta capa no las volvió a medir" in text


def test_h3_la_medicion_de_la_vista_previa_lleva_su_limite():
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    assert "+15,2 mmHg" in text and "+16,9 y +16,3" in text
    assert "NO es evidencia de que el linaje real acepte el núcleo" in text


# ---------------------------------------------------------------------------------------------------------------------
# i) El registro sellado
# ---------------------------------------------------------------------------------------------------------------------
def build() -> dict:
    """El registro del paquete, sellado. Medido: ninguna de sus cifras se escribe a mano."""
    expedientes = measure.dossiers()
    body = {
        "record_type": "PHASE13_HUMAN_REVIEW_PACKAGE",
        "package_id": rp.PACKAGE_ID,
        "version": rp.VERSION,
        "state": "PREPARED_FOR_HUMAN_REVIEW_NOT_REVIEWED",
        "statement": rp.STATEMENT,
        "what_it_is": ("Un solo texto con las trayectorias que esperan revisión clínica humana, ordenadas por cuánta "
                       "integración desbloquea revisarlas y con las ocho piezas que el mandato enumera. Empaquetar no es "
                       "certificar y certificar no es validar clínicamente."),
        "document": str(rp.DOCUMENTO.relative_to(ROOT)),
        "document_sha256": hr.file_sha256(rp.DOCUMENTO),
        "summary": measure.summary(),
        "order_rule": [{"quantity": name, "direction": direction, "why": why} for name, direction, why in rp.ORDER_RULE],
        "order_is_not": list(rp.ORDER_IS_NOT),
        "groups": [{
            "set_id": group["set_id"], "file": group["file"], "record_type": group["record_type"],
            "trajectories": group["trayectorias_sin_veredicto"],
            "decisions_it_would_inform": [decision["decision"] for decision in group["decisions"] if decision["informs"]],
            "decisions_it_would_not_inform": {decision["decision"]: decision["why_it_does_not_inform"]
                                              for decision in group["decisions"] if not decision["informs"]},
            "reviewable_today": group["revisable_hoy"], "blockers": group["blockers"],
            "candidate": group["candidate"], "limitations": [part["id"] for part in group["uncertainty"]["limitations"]],
            "cannot_conclude": [{"id": reason["id"], "trajectories": reason["trajectories"]}
                                for reason in group["uncertainty"]["cannot_conclude"]],
            "trajectory_ids": [trajectory["trajectory_id"] for trajectory in group["trajectories"]],
        } for group in expedientes],
        "human_verdicts_that_already_exist": measure.already_judged(),
        "gates": [dict(gate) for gate in rp.GATES],
        "measured_tonight_and_cited_not_remeasured": [dict(part) for part in rp.MEASURED_TONIGHT],
        "limitations": [dict(part) for part in LIMITATIONS],
        "supersedes": {"record": rp.ANTECESOR, "record_id": rp.ANTECESOR_ID, "file_sha256": rp.ANTECESOR_SHA256,
                       "why": rp.ANTECESOR_WHY,
                       "the_antecedent_is_not_rewritten": "un registro generado es inmutable; esta representación es un sucesor"},
        "no_human_review_has_occurred": True,
        "nothing_here_is_clinically_validated": True,
    }
    body["provenance"] = hr.provenance(
        record_id=rp.PACKAGE_ID, generated_on=rp.GENERATED_ON,
        generating_code={
            "review_package/__init__.py": hr.file_sha256(ROOT / "review_package" / "__init__.py"),
            "review_package/measure.py": hr.file_sha256(ROOT / "review_package" / "measure.py"),
            "review_package/render.py": hr.file_sha256(ROOT / "review_package" / "render.py"),
            "test_review_package.py::declarations": hr.digest_of({"version": VERSION, "limitations": LIMITATIONS}),
        },
        supersedes={"record": rp.ANTECESOR, "file_sha256": rp.ANTECESOR_SHA256},
        source_data={"census": census.summary(), "sets": sorted(entry["file"] for entry in census.sets()),
                     "document_sha256": hr.file_sha256(rp.DOCUMENTO)})
    return hr.seal(body)


def test_i1_el_registro_esta_escrito_y_su_digesto_recomputa():
    stored = json.loads(rp.RECORD_PATH.read_text(encoding="utf-8"))
    assert stored["record_digest"] == hr.seal({key: value for key, value in stored.items()
                                               if key != "record_digest"})["record_digest"]


def test_i2_el_registro_no_declara_ninguna_revision_humana():
    stored = json.loads(rp.RECORD_PATH.read_text(encoding="utf-8"))
    assert stored["no_human_review_has_occurred"] is True
    assert stored["nothing_here_is_clinically_validated"] is True
    assert stored["state"] == "PREPARED_FOR_HUMAN_REVIEW_NOT_REVIEWED"


def test_i3_el_registro_esta_indexado_y_el_indice_no_tiene_problemas():
    assert hr.record_problems(json.loads(rp.RECORD_PATH.read_text(encoding="utf-8"))) == []
    assert hr.index_problems() == []
    entry = hr.load_index()["records"][rp.RECORD_PATH.name]
    assert entry["class"] == hr.VERSIONED
    assert entry["file_sha256"] == hr.file_sha256(rp.RECORD_PATH)


def test_i4_el_registro_fija_el_documento_que_describe():
    stored = json.loads(rp.RECORD_PATH.read_text(encoding="utf-8"))
    assert stored["document_sha256"] == hr.file_sha256(rp.DOCUMENTO)


def test_i5_el_sucesor_nombra_al_antecesor_y_no_lo_reescribe():
    antecedent = ROOT / "docs" / "revision" / rp.ANTECESOR
    assert antecedent.exists(), "el antecesor no se borra"
    assert hr.file_sha256(antecedent) == rp.ANTECESOR_SHA256, "el antecesor no se reescribe: sus bytes son los fijados"
    stored = json.loads(rp.RECORD_PATH.read_text(encoding="utf-8"))
    assert stored["supersedes"]["record"] == rp.ANTECESOR
    assert stored["supersedes"]["file_sha256"] == rp.ANTECESOR_SHA256
    assert stored["provenance"]["supersedes"]["record"] == rp.ANTECESOR
    assert stored["supersedes"]["why"]


def test_i6_el_antecesor_sigue_indexado_junto_al_sucesor():
    records = hr.load_index()["records"]
    assert rp.ANTECESOR in records and rp.RECORD_PATH.name in records
    assert records[rp.ANTECESOR]["file_sha256"] == rp.ANTECESOR_SHA256


# ---------------------------------------------------------------------------------------------------------------------
# j) La segunda medición de la ruta, que es lo que el sucesor añade
# ---------------------------------------------------------------------------------------------------------------------
def test_j1_el_censo_de_modulos_raiz_no_ve_la_ruta_del_opioide():
    """Lo que motivó el sucesor, medido y no supuesto."""
    entry = [part for part in census.sets() if part["file"] == "PHASE4_OPIOID_REVIEW_SET.json"][0]
    assert entry["route"]["has_a_route"] is False
    assert entry["route"]["owned_by"] == [] and entry["route"]["page_in_app"] == []


def test_j2_la_ruta_existe_por_un_paquete_de_directorio():
    """*[2027-01-01, `TD-2556`: **ADAPTADA**, no aflojada.]* Esta prueba medía la ruta de la representación
    **superada** del opioide, que sólo alcanzaba `PHASE10_TRAJECTORY_REVIEW_PACKAGE_V1.json`. Al sellarse la V3 del
    paquete de trayectorias, la V1 dejó de estar nombrada en el código del paquete --`ANTECESOR` nombra ahora a la
    V2-- y esa ruta desapareció. Es coherente y no es un defecto: una representación superada no se abre.

    Lo que la prueba existe para medir --que un **paquete de directorio** da una ruta que el censo de módulos raíz no
    ve, porque deriva las trayectorias por medición sin nombrar el archivo-- se mide donde esa ruta existe de verdad:
    sobre la representación VIVA. El nombre del registro se **deriva** del paquete en vez de escribirse, que es la
    forma que no envejece con el próximo sucesor, y se conserva la otra mitad: la superada no tiene ruta.

    *[2027-01-01, integración: la causa raíz, que halló la línea de las deudas (`TD-2409`)]* Lo que hacía falsa la
    medición anterior era del modo más difícil de ver: el V1 **nombra** el archivo del opioide en su constante
    `ANTECESOR` y nunca lo abre, y la medición comparaba subcadenas del texto del módulo, así que un nombre citado
    en una constante contaba igual que una ruta construida. Ahora se exige que el nombre sea el operando de un `/`
    o el argumento de un lector (`_builds_a_path_to`, por AST), que es lo que distingue **nombrar** de **cargar**.
    Esta prueba conserva la forma **derivada** del nombre, en vez de escribir la V2 literal, porque al sellarse la
    V3 del paquete la V2 dejó de ser la representación viva: derivarlo es lo que no envejece con el sucesor.
    """
    import trajectory_package.index as tindex

    through = measure.route_through_a_package("PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json")
    assert through["has_a_route"] is True
    assert through["packages"] == ["trajectory_package"]
    assert tindex.RECORD_PATH.name in through["records"], through["records"]
    assert through["flag"] == "MRS_TRAJECTORY_PACKAGE"
    # Y la representación superada ya no se alcanza, porque el paquete dejó de nombrar el registro que la listaba.
    superada = measure.route_through_a_package("PHASE4_OPIOID_REVIEW_SET.json")
    assert superada["has_a_route"] is False and superada["records"] == [], superada


def test_j2b_control_nombrar_un_registro_no_es_cargarlo():
    """*[`TD-2409`, 2027-01-01]* El control que hace morder al anterior, en las dos direcciones.

    La representación superada **sigue nombrada**, palabra por palabra, en `trajectory_package/index.py`: es el valor
    de `ANTECESOR`. Si la medición volviera a contar el texto, esta prueba se pondría roja, porque diría que tiene
    ruta. Y el registro del propio paquete --que el paquete tampoco carga-- tampoco la tiene.
    """
    import pathlib

    import trajectory_package.index as tindex
    fuente = pathlib.Path("trajectory_package/index.py").read_text(encoding="utf-8")
    #: El registro que el paquete **nombra** como su antecesor declarado, justamente para decir que ya no lo dibuja,
    #: y el que **carga** de verdad. *[2027-01-01, integración]* Los dos se **derivan** del módulo en vez de
    #: escribirse: cuando esta prueba se escribió el citado era el V1 y el cargado el V2, y al sellarse el V3 del
    #: paquete ambos avanzaron un puesto, dejando el control sin material y rojo. Derivarlos es la misma lección que
    #: `test_j2` ya aplica: lo que no envejece con el próximo sucesor. Lo exigido no cambia --un nombre citado no es
    #: una ruta, y uno cargado sí-- y si la medición volviera a contar el texto, esto se pondría rojo igual.
    antecesor = tindex.ANTECESOR
    cargado = tindex.RECORD_PATH.name
    assert antecesor != cargado, (antecesor, cargado)
    assert f'ANTECESOR = "{antecesor}"' in fuente, "si el nombre ya no estuviera citado, esto no mediría nada"
    assert not measure._builds_a_path_to(fuente, antecesor, where="index.py")
    # y el que sí se carga, en la misma fuente, por la misma medición: las dos direcciones
    assert measure._builds_a_path_to(fuente, cargado, where="index.py")
    # de modo que la representación superada del opioide deja de tener ruta, y la viva la conserva
    assert measure.route_through_a_package("PHASE4_OPIOID_REVIEW_SET.json") == {
        "packages": [], "records": [], "has_a_route": False, "flag": None}
    assert measure.route_through_a_package("PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json")["has_a_route"] is True


def test_j2c_la_medicion_distingue_construir_una_ruta_de_citar_un_nombre():
    """Las dos direcciones de `_builds_a_path_to`, sobre fuente sintética: positivo y negativo, sin tocar el árbol."""
    nombre = "UN_REGISTRO.json"
    for fuente in (f'RUTA = CARPETA / "{nombre}"',
                   f'datos = json.loads(Path("{nombre}").read_text())',
                   f'texto = open("{nombre}").read()',
                   f'CUERPO = json.load(AQUI / "{nombre}")'):
        assert measure._builds_a_path_to(fuente, nombre), fuente
    for fuente in (f'ANTECESOR = "{nombre}"',
                   f'#: el antecesor es {nombre}',
                   f'MENSAJE = f"superado por {nombre}"',
                   f'TABLA = {{"was": "{nombre}"}}',
                   # y la otra mitad de `TD-2409`: un nombre que CONTIENE al del archivo no es el archivo
                   f'RUTA = CARPETA / "UN_REGISTRO_SUCCESSOR.json"',
                   f'datos = json.loads(Path("OTRO_UN_REGISTRO.json").read_text())'):
        assert not measure._builds_a_path_to(fuente, nombre), fuente


def test_j3_control_negativo_un_conjunto_sin_ninguna_ruta():
    through = measure.route_through_a_package("PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET.json")
    assert through["has_a_route"] is False and through["packages"] == []


def test_j4_el_opioide_queda_abrible_y_la_region_conjunta_no():
    """ADAPTADA el 2026-12-31 (`TD-2403`): el conjunto del opioide que se abre hoy es su representación **viva**.

    `groups_awaiting_review` sólo nombra grupos vivos, y el 2026-12-31 la representación que esta prueba nombraba quedó
    superada por `PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json`. Lo que la prueba afirma no se afloja --el opioide se abre y
    la región conjunta no, y la cifra sigue siendo 38--, pero ahora lo afirma del archivo que una persona docente
    abriría de verdad, y la ruta se comprueba hasta el registro sucesor del paquete, que es quien la da.
    """
    rows = {group["file"]: group for group in measure.groups_awaiting_review()}
    assert "PHASE4_OPIOID_REVIEW_SET.json" not in rows, "la representación superada no es un grupo vivo"
    vivo = rows["PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json"]
    assert vivo["revisable_hoy"] is True and vivo["blockers"] == []
    # *[2027-01-01, `TD-2556`]* El nombre del registro se deriva del paquete en vez de escribirse: al sellarse la V3
    # esta lista pasó a llevar las dos representaciones que el código nombra, y fijar una a mano vuelve a envejecer con
    # el próximo sucesor. Lo que importa, y es lo que se exige, es que la ruta alcance el registro VIVO.
    import trajectory_package.index as tindex
    assert tindex.RECORD_PATH.name in vivo["route_through_a_package"]["records"], vivo["route_through_a_package"]
    assert rows["PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET.json"]["revisable_hoy"] is False
    assert measure.summary()["trajectories_reviewable_today"] == 38


def test_j5_el_orden_no_cambio_al_corregir_la_ruta():
    """La corrección mueve una cifra, no la prioridad: la hemorragia digestiva sigue primera por decisiones."""
    assert [group["set_id"] for group in measure.groups_awaiting_review()][0].startswith("GI_STAGE_3B")


def test_j6_el_documento_dice_como_se_abre_cada_grupo():
    text = rp.DOCUMENTO.read_text(encoding="utf-8")
    assert text.count("* **Cómo se abre:**") == len(measure.groups_awaiting_review())
    assert "MRS_TRAJECTORY_PACKAGE" in text
    assert "**de ninguna manera hoy**" in text


def write_package() -> str:
    """Escribe el registro. Herramienta: ninguna prueba la llama, y un registro ya escrito con otros bytes NO se sobrescribe."""
    return hr.write(rp.RECORD_PATH, build())


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{rp.RECORD_PATH}: {write_package()}")
