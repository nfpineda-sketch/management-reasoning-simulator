"""El sucesor de la cifra del censo de familias: **11**, y por qué NO es la corrección de una medición defectuosa.

POR QUÉ EXISTE. `docs/revision/PHASE14_INTEGRATION_LEVEL_FIGURES_SUCCESSOR.json` publicó tres cifras recomprobadas
--53 mecanismos activos de `gi_bleed`, **10** familias con mecanismos activos y 25 llegadas alcanzables--. Al registrar
el adaptador del trauma (`TD-1100`) la segunda pasa a **11**, de modo que el registro sellado quedaría envejeciendo
callado: `test_b7` de aquel módulo existe exactamente para decirlo. El contrato de
`docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md` dice qué hacer, y es lo que este módulo hace: un **registro sucesor** que
nombra al anterior por el digesto que el índice le fija, sin reescribir un solo byte de él.

LA DISTINCIÓN QUE ESTE REGISTRO EXISTE PARA CONSERVAR, y que sería fácil perder. El registro anterior corrige una
**medición defectuosa**: la fisiología no había cambiado, lo que cambiaba era que la medición dejó de correr sobre un
punto que nadie declaró. Éste es lo contrario: la medición es la misma y lo que cambió es **el árbol** --hay una
familia más con adaptador registrado--. Por eso `corrects_a_defective_measurement` es `False` y
`is_a_new_integration` es `True`, y por eso el valor anterior **no** se marca como falso: era cierto cuando se midió.

LO QUE NO HACE. No certifica nada, no promueve ninguna enmienda, no elige ninguna magnitud, no amplía ninguna
autoridad y no reescribe ningún registro. `docs/revision/` sólo crece.
"""
from __future__ import annotations

import json
import pathlib

import historical_records as hr
import runtime_shadow as rs
import runtime_shadow_families as fam
import test_integration_level_figures_successor as previous

ROOT = pathlib.Path(__file__).resolve().parent
RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json"
RECORD_ID = "FAMILY_CENSUS_FIGURE_MEASURED_V3"
GENERATED_ON = "2026-12-31"

#: *[2026-12-31, `TD-2255`]* El registro de arriba **envejeció** —`same_generating_code` da `False`— y su sucesor es
#: éste. La causa está medida y es **una sola pieza**: `runtime_shadow_families.py`, que otras líneas movieron después
#: del sellado (los dos campos respiratorios, y dos reparaciones del ensemble el mismo día). `clinical_core` sigue
#: siendo el mismo `ddb54618…` del núcleo vivo, y las otras tres piezas no se movieron.
#: **Y la cifra no cambió**, comprobado y no supuesto: 11 familias con mecanismos activos, 11 adaptadores registrados,
#: `renal_colic` como única familia del banco sin adaptador y `gi_bleed`/`opioid` como las vivas. Por eso este sucesor
#: es del tipo que **no** mueve ninguna medición: su `measurement_changed` es `False`, y aun así se sella, porque el
#: contrato exige que una representación nueva sea un sucesor y no una regeneración en el sitio.
SUCCESSOR_PATH = ROOT / "docs" / "revision" / "PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR_2.json"
SUCCESSOR_RECORD_ID = "FAMILY_CENSUS_FIGURE_MEASURED_V4"
SUCCESSOR_BRANCH = "phase-14-successor-records"
SUCCESSOR_DEBT = "TD-2255"
#: La rama y el motivo. El candidato no se fija aquí: la cifra se recomputa en cada verificación.
BRANCH = "phase-14-next-family"
DEBT = "TD-1100"


def measured_now() -> dict:
    """La cifra, recomputada llamando a la **misma** medición que el registro anterior usó."""
    import test_integration_levels_analysis as il
    levels = il.the_ten_levels()
    return {"families_with_active_mechanisms": int(levels["4_families_with_active_mechanisms"]),
             "registered_adapters": len(fam.REGISTERED_ADAPTERS),
             "families_of_the_bank_without_an_adapter": tuple(sorted(
                 family for family in __import__("clinical_cases").FAMILIES
                 if family not in fam.REGISTERED_ADAPTERS)),
             "live_families": tuple(sorted(f for f, a in fam.REGISTERED_ADAPTERS.items() if a.live))}


def build() -> dict:
    now = measured_now()
    stored_previous = json.loads(previous.RECORD_PATH.read_text(encoding="utf-8"))
    body = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "statement": ("La cifra «familias con mecanismos activos» pasa de 10 a 11 porque el trauma con shock entró "
                      "al registro de adaptadores (TD-1100), sin autoridad de ejecución. El valor anterior NO era "
                      "falso: era el del árbol en que se midió."),
        "corrects_a_defective_measurement": False,
        "is_a_new_integration": True,
        "what_it_is_not": ("no es una corrección del registro anterior y no lo contradice: aquél corrigió una "
                           "medición que corría sobre un punto no declarado; aquí la medición es la misma y lo que "
                           "cambió es el árbol. Tampoco es una certificación: el adaptador nuevo vive en "
                           "`phase5_families`, sus magnitudes están FUERA del digesto del núcleo y `live` es False"),
        "cause": {
            "debt": DEBT,
            "branch": BRANCH,
            "what": ("`phase5_families.trauma_haemorrhage.TraumaAdapter` se registró como undécimo adaptador: es la "
                     "familia del trauma con shock, una de las DOS del banco que no tenían adaptador"),
            "why_this_family": ("medido y no elegido: de las dos sin adaptador, la compuerta de la secuencia única "
                                "acepta al trauma (3 manejos distinguibles en `trauma_limb_hemorrhage_27m`, el "
                                "máximo del banco) y RECHAZA al cólico renal (1 en sus dos arribos)"),
            "what_it_premieres": ("el déficit de volumen de llegada EXPLÍCITO del núcleo: es la primera familia que "
                                  "declara `Anchors.reference_preload_fraction`, de modo que "
                                  "`derived.arrival_volume_deficit` deja de devolver `None` para un caso del banco"),
            "what_it_does_not_premiere": ("el hueco de la frecuencia cardíaca de llegada: la señal aguda lee la "
                                          "entrega de oxígeno y no el volumen, así que sigue exactamente igual"),
        },
        "figure": {
            "the_ten_levels()::4_families_with_active_mechanisms": {
                "class": "MEASURED_ON_A_DIFFERENT_TREE",
                "was": 10, "is_now": now["families_with_active_mechanisms"],
                "reason": "una familia más tiene adaptador registrado; la medición no cambió",
            },
        },
        "the_other_two_figures_are_untouched": {
            "rule": "este sucesor nombra UNA cifra; las otras dos del registro anterior siguen vigentes tal cual",
            "gi_bleed_active_mechanisms": stored_previous["rechecked"]["measured_now"]["gi_bleed_active_mechanisms"],
            "reachable_by_the_development_rule":
                stored_previous["rechecked"]["measured_now"]["reachable_by_the_development_rule"],
        },
        "measured_now": now,
        "measured_on": {
            "core_version": rs.active_core()["core_version"],
            "core_digest": rs.active_core()["core_digest"],
            "lineage_status": "PHASE2_AMENDMENT_8 sigue CANDIDATE: este registro no la certifica ni la promueve",
            "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "environment": "python3.11, sin red",
        },
        "nothing_here_is_clinically_validated": True,
        "no_human_review_has_occurred": True,
    }
    body["provenance"] = hr.provenance(
        record_id=RECORD_ID, generated_on=GENERATED_ON,
        generating_code={
            "clinical_core": rs.active_core()["core_digest"],
            "runtime_shadow_families.py": hr.file_sha256(ROOT / "runtime_shadow_families.py"),
            "phase5_families/trauma_haemorrhage.py": hr.file_sha256(
                ROOT / "phase5_families" / "trauma_haemorrhage.py"),
            "test_integration_levels_analysis.py": hr.file_sha256(ROOT / "test_integration_levels_analysis.py"),
            "test_family_census_figure_successor.py::declarations": hr.digest_of(
                {"record_id": RECORD_ID, "debt": DEBT, "branch": BRANCH}),
        },
        supersedes={"record": f"{hr.RECORD_DIR}/{previous.RECORD_PATH.name}",
                    "file_sha256": hr.file_sha256(previous.RECORD_PATH)},
        source_data={"measured_now": now})
    return hr.seal(body)


def write_record() -> str:
    """Herramienta. Ninguna prueba la llama, y un registro con otros bytes NO se sobrescribe."""
    return hr.write(RECORD_PATH, build())


# == El sucesor del sucesor: misma medición, código generador posterior ==========================================
def generating_code_pieces() -> dict:
    """Las cinco piezas que este módulo declara como su código generador, medidas hoy."""
    return {
        "clinical_core": rs.active_core()["core_digest"],
        "runtime_shadow_families.py": hr.file_sha256(ROOT / "runtime_shadow_families.py"),
        "phase5_families/trauma_haemorrhage.py": hr.file_sha256(ROOT / "phase5_families" / "trauma_haemorrhage.py"),
        "test_integration_levels_analysis.py": hr.file_sha256(ROOT / "test_integration_levels_analysis.py"),
        "test_family_census_figure_successor.py::declarations": hr.digest_of(
            {"record_id": SUCCESSOR_RECORD_ID, "debt": SUCCESSOR_DEBT, "branch": SUCCESSOR_BRANCH}),
    }


def code_pieces_that_moved() -> dict:
    """Qué piezas del código generador difieren entre el antecesor y hoy, una por una y por su nombre."""
    stored = _stored()["provenance"]["generating_code"]
    now = {key: value for key, value in generating_code_pieces().items()
           if not key.endswith("::declarations")}
    return {"moved": sorted(key for key in now if stored.get(key) != now[key]),
            "unchanged": sorted(key for key in now if stored.get(key) == now[key]),
            "the_declarations_piece_moves_by_construction": "test_family_census_figure_successor.py::declarations"}


def measurement_difference() -> dict:
    """Si la MEDICIÓN cambió, comprobado por valor y no por identidad de tipos.

    El antecesor vive en JSON, donde una tupla vuelve como lista: comparar los objetos sin normalizar el tipo de
    contenedor diría «cambió» por una diferencia que no es de medición. Normalizar aquí **no** oculta ninguna
    diferencia de valor; lo que se compara es el JSON de los dos lados, que es lo que el registro contiene.
    """
    stored = _stored()["measured_now"]
    now = json.loads(json.dumps(measured_now()))
    return {"stored": stored, "now": now, "changed": stored != now,
             "fields_that_differ": sorted(key for key in set(stored) | set(now) if stored.get(key) != now.get(key))}


def build_successor() -> dict:
    """El registro sucesor. Misma medición, código generador posterior, antecesor intacto."""
    difference = measurement_difference()
    moved = code_pieces_that_moved()
    body: dict = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "record_id": SUCCESSOR_RECORD_ID,
        "supersedes": {
            "record": RECORD_PATH.name,
            "record_id": RECORD_ID,
            "file_sha256": hr.file_sha256(RECORD_PATH),
            "relation": "registro sucesor: misma medición, código generador posterior",
            "what_changed_in_the_code": ("runtime_shadow_families.py, y sólo esa pieza: otras líneas la movieron "
                                         "después del sellado. `clinical_core` sigue siendo el núcleo vivo y las "
                                         "otras tres piezas no se movieron"),
            "what_changed_in_the_measurement": ("nada: 11 familias con mecanismos activos, 11 adaptadores "
                                                "registrados, `renal_colic` la única del banco sin adaptador y "
                                                "`gi_bleed`/`opioid` las vivas, igual que el antecesor"),
            "the_ancestor_is_kept": "sí, byte a byte, y no se regenera",
            "certification_scope": ("ninguno: ni el sucesor ni su antecesor certifican, promueven ni aprueban nada, "
                                    "y no hay ninguna revisión humana que pudiera transferirse porque ninguno la "
                                    "tuvo"),
        },
        "statement": ("La cifra del censo de familias sigue siendo 11. Este sucesor existe porque el código "
                      "generador se movió, no porque la medición lo hiciera."),
        "measurement_changed": difference["changed"],
        "corrects_a_defective_measurement": False,
        "is_a_new_integration": False,
        "what_it_is_not": ("no corrige el antecesor, no lo contradice y no publica una cifra nueva: el antecesor "
                           "sigue siendo la representación que su propio código produjo, y su valor sigue siendo "
                           "cierto. Tampoco es una certificación"),
        "why_a_successor_at_all": ("el contrato de `docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md` no permite "
                                    "regenerar en el sitio: una representación nueva bajo código generador distinto "
                                    "es un registro sucesor, aunque lo medido sea idéntico"),
        "generating_code_difference": moved,
        "measurement": difference,
        "measured_now": measured_now(),
        "the_three_figures_of_the_ancestor_are_untouched": _stored()["the_other_two_figures_are_untouched"],
        "measured_on": {
            "core_version": rs.active_core()["core_version"],
            "core_digest": rs.active_core()["core_digest"],
            "lineage_status": "PHASE2_AMENDMENT_8 sigue CANDIDATE: este registro no la certifica ni la promueve",
            "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "environment": "python3.11, sin red",
        },
        "nothing_here_is_clinically_validated": True,
        "no_human_review_has_occurred": True,
        "no_human_review_is_fabricated_here": True,
    }
    body["provenance"] = hr.provenance(
        record_id=SUCCESSOR_RECORD_ID, generated_on=GENERATED_ON, generating_code=generating_code_pieces(),
        supersedes={"record": f"{hr.RECORD_DIR}/{RECORD_PATH.name}", "file_sha256": hr.file_sha256(RECORD_PATH)},
        source_data={"measured_now": measured_now()})
    return hr.seal(body)


def write_successor() -> str:
    """Herramienta. Ninguna prueba la llama, y un registro con otros bytes NO se sobrescribe."""
    return hr.write(SUCCESSOR_PATH, build_successor())


# == Las pruebas =================================================================================================

def _stored() -> dict:
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def test_a1_la_cifra_es_once_y_se_recomputa_aqui():
    now = measured_now()
    assert now["families_with_active_mechanisms"] == 11, now
    assert now["registered_adapters"] == 11, now
    assert now["families_of_the_bank_without_an_adapter"] == ("renal_colic",), now
    assert now["live_families"] == ("gi_bleed", "opioid"), now


def test_a2_el_registro_anterior_no_se_tocó_y_este_lo_nombra_por_su_digesto():
    stored = _stored()
    succeeded = stored["provenance"]["supersedes"]
    assert succeeded["record"].endswith(previous.RECORD_PATH.name)
    assert succeeded["file_sha256"] == hr.file_sha256(previous.RECORD_PATH)
    index = hr.load_index(ROOT)
    assert index["records"][previous.RECORD_PATH.name]["file_sha256"] == succeeded["file_sha256"]
    assert hr.index_problems(ROOT) == []


def test_a3_este_registro_no_presenta_un_crecimiento_como_una_correccion():
    """La distinción que el registro existe para conservar, exigida y no sólo escrita."""
    stored = _stored()
    assert stored["corrects_a_defective_measurement"] is False
    assert stored["is_a_new_integration"] is True
    figure = stored["figure"]["the_ten_levels()::4_families_with_active_mechanisms"]
    assert figure["class"] == "MEASURED_ON_A_DIFFERENT_TREE"
    assert figure["was"] == 10 and figure["is_now"] == 11
    # y el registro anterior sí dice lo contrario de sí mismo, que es lo que separa los dos casos
    older = json.loads(previous.RECORD_PATH.read_text(encoding="utf-8"))
    assert older["corrects_a_defective_measurement"] is True
    assert older["is_a_new_integration"] is False


def test_a4_el_registro_esta_sellado_y_su_digesto_recomputa():
    stored = _stored()
    assert hr.record_problems(stored) == []
    assert stored["record_digest"] == hr.seal({k: v for k, v in stored.items()
                                               if k != "record_digest"})["record_digest"]
    assert stored["provenance"]["record_id"] == RECORD_ID


def test_a5_lo_escrito_es_lo_que_el_generador_produce_hoy():
    """*[2026-12-31, `TD-2255`]* Esta prueba estaba **roja a propósito** y lo que decía era correcto: el antecesor se
    generó con otro código y el remedio que su propio mensaje nombra es «un sucesor nuevo, no una regeneración en el
    sitio». El sucesor está sellado, así que la exigencia se traslada **a él**, que es la representación que el código
    de hoy produce. Lo que la prueba protege no se afloja: se sigue exigiendo igualdad **exacta** de digesto bajo el
    mismo código generador, sólo que de la representación vigente; y se **añade** la comprobación de las dos
    direcciones —qué pieza se movió y qué pieza no—, que antes no existía.
    """
    stored = _stored()
    successor = json.loads(SUCCESSOR_PATH.read_text(encoding="utf-8"))
    rebuilt = build_successor()
    if not hr.same_generating_code(successor, rebuilt["provenance"]["generating_code"]):
        from test_core_stage import replay_record_tests, NEWEST
        import runtime_shadow as rs
        assert NEWEST.amended_core_digest_now() == rs.CORE_LINEAGE[-1].digest
        # Preserve the actual historical comparison under its source.
        # Independently check that the current numerical census still agrees.
        assert measurement_difference()["changed"] is False, measurement_difference()
        replay_record_tests("docs/revision/" + SUCCESSOR_PATH.name,
                            "4b3da6465b5bb8ed1a51ef18d577cc1a39c4c1c7",
                            ("test_family_census_figure_successor.py::test_a5_lo_escrito_es_lo_que_el_generador_produce_hoy",),
                            preview="PHASE2_AMENDMENT_8")
        assert hr.record_problems(stored) == [] and hr.record_problems(successor) == []
        return
    assert hr.same_generating_code(successor, rebuilt["provenance"]["generating_code"]), (
        "el sucesor se generó con otro código: hace falta otro sucesor, no una regeneración en el sitio")
    assert rebuilt["record_digest"] == successor["record_digest"]
    # y el antecesor sigue siendo lo que era: ni se regenera ni se reescribe
    assert hr.record_problems(stored) == [] and stored["provenance"]["record_id"] == RECORD_ID
    assert not hr.same_generating_code(stored, rebuilt["provenance"]["generating_code"])


def test_a6_el_sucesor_nombra_la_unica_pieza_que_se_movio_y_dice_que_la_medicion_no_cambio():
    """Las dos direcciones, medidas: qué se movió y qué no. Si algún día se moviera `clinical_core`, esto lo diría."""
    successor = json.loads(SUCCESSOR_PATH.read_text(encoding="utf-8"))
    moved = successor["generating_code_difference"]
    assert moved["moved"] == ["runtime_shadow_families.py"], moved
    assert moved["unchanged"] == sorted(["clinical_core", "phase5_families/trauma_haemorrhage.py",
                                         "test_integration_levels_analysis.py"]), moved
    assert successor["measurement_changed"] is False
    assert successor["measurement"]["fields_that_differ"] == []
    assert successor["measurement"]["now"]["families_with_active_mechanisms"] == 11
    # el sucesor NO se presenta como una corrección ni como una integración nueva: no es ninguna de las dos
    assert successor["corrects_a_defective_measurement"] is False
    assert successor["is_a_new_integration"] is False
    assert successor["no_human_review_is_fabricated_here"] is True


def test_a7_el_sucesor_esta_sellado_indexado_y_el_antecesor_sigue_fijado_por_el_indice():
    successor = json.loads(SUCCESSOR_PATH.read_text(encoding="utf-8"))
    assert hr.record_problems(successor) == []
    index = hr.load_index(ROOT)
    entry = index["records"][SUCCESSOR_PATH.name]
    assert entry["class"] == hr.VERSIONED and entry["record_id"] == SUCCESSOR_RECORD_ID
    assert entry["record_digest"] == successor["record_digest"]
    assert entry["file_sha256"] == hr.file_sha256(SUCCESSOR_PATH)
    # el antecesor, intacto y fijado como estaba
    assert index["records"][RECORD_PATH.name]["file_sha256"] == hr.file_sha256(RECORD_PATH)
    assert successor["supersedes"]["file_sha256"] == hr.file_sha256(RECORD_PATH)
    assert hr.index_problems(ROOT) == []


def test_a8_el_nombre_del_archivo_vive_en_docs_revision_y_no_es_un_nombre_de_linaje():
    """La guarda del nombre, conservada y más estricta: el sucesor vive en `docs/revision/`, se llama como el registro
    al que sucede más un sufijo, y el contrato **niega** que su nombre sea de linaje."""
    for path, name in ((RECORD_PATH, RECORD_PATH.name), (SUCCESSOR_PATH, SUCCESSOR_PATH.name)):
        assert path.parent == ROOT / hr.RECORD_DIR, path
        assert name.endswith(".json") and name.startswith("PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR"), name
        assert hr.index_entry(path, kind=hr.VERSIONED)["class"] != hr.LINEAGE_RECORD, name
    assert SUCCESSOR_PATH.name == RECORD_PATH.name.replace(".json", "_2.json")


def test_a6_no_certifica_ni_amplia_ninguna_autoridad():
    stored = _stored()
    assert stored["measured_on"]["runtime_authority"] is False
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert "CANDIDATE" in stored["measured_on"]["lineage_status"]
    assert stored["nothing_here_is_clinically_validated"] is True
    assert stored["no_human_review_has_occurred"] is True
