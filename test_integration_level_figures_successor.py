"""El sucesor versionado de las tres cifras que el resolvedor de puntos publicó mal (`TD-862`).

**Esto corrige una medición defectuosa. NO es una integración nueva.** Las tres cifras salían de que `_point_index`
devolvía **el extremo superior** de cada región declarada ante cualquier nombre de punto no reconocido, sin validar, y
las tres **subestimaban a la misma familia** -- `gi_bleed`, la única con autoridad viva de desarrollo --. La guarda que
lo cierra (`runtime_shadow_families.POINT_NAMES` y un `_point_index` que **lanza**) ya está integrada; lo que faltaba es
**publicar** las cifras ciertas sin reescribir las anteriores.

CÓMO SE PUBLICAN. Por el contrato de `docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md`: un registro generado es inmutable y
una representación nueva es un **registro sucesor** que nombra al anterior. Aquí el antecesor **no** es un registro de
`docs/revision/` sino el texto publicado y los comentarios de los módulos, así que `supersedes` es `None` y los
antecesores van nombrados con sus **valores literales** dentro del propio registro, igual que hizo
`PHASE12_MECHANISM_MATRIX_SUCCESSOR.json`. Nada publicado se reescribe y `docs/revision/` sólo crece.

LAS TRES CIFRAS SE RECOMPROBARON AQUÍ, sobre el árbol de hoy y llamando a las tres mediciones, en vez de copiarse del
registro de deuda. Y se declara aparte que **otras** cifras de la misma tabla también se movieron, por una causa
**distinta** (el censo de ACS de `TD-597`): sin eso, leer la tabla entera como corregida por este defecto sería
presentar un crecimiento del censo como una corrección.

SÓLO LECTURA sobre la fisiología: no toca `clinical_core/`, no elige ninguna magnitud, no mueve ningún corte, no amplía
ninguna autoridad y no certifica nada.
"""
from __future__ import annotations

import json
import pathlib

import historical_records as hr
import runtime_shadow as rs
import runtime_shadow_families as fam
import test_integration_levels_analysis as il

ROOT = pathlib.Path(__file__).resolve().parent
RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_INTEGRATION_LEVEL_FIGURES_SUCCESSOR.json"
RECORD_ID = "INTEGRATION_LEVEL_FIGURES_MEASURED_V2"
GENERATED_ON = "2026-12-31"
#: El candidato sobre el que se recomprobaron las tres cifras.
CANDIDATE = "d10a4249"

#: Los antecesores: dónde vive cada cifra anterior, con su valor literal. Ninguno se toca.
ANTECEDENTS = {
    "docs/JORNADA_NOCTURNA_INFORME.md": {
        "what": "la tabla «Las tres cifras publicadas que eran falsas», con las dos columnas",
        "values": {"gi_bleed_active_mechanisms": 0, "families_with_active_mechanisms": 9,
                   "reachable_by_the_development_rule": 23},
    },
    "docs/REGISTRO_DEUDA_TECNICA.md::TD-862": {
        "what": "la misma tabla, con el nombre de la medición que produce cada cifra",
        "values": {"gi_bleed_active_mechanisms": 0, "families_with_active_mechanisms": 9,
                   "reachable_by_the_development_rule": 23},
    },
    "test_integration_levels_analysis.py::POINT": {
        "what": "el comentario del módulo, que ya declara las tres con su valor anterior y el nuevo",
        "values": {"gi_bleed_active_mechanisms": 0, "families_with_active_mechanisms": 9,
                   "reachable_by_the_development_rule": 23},
    },
}

#: Por qué la familia que hizo lo correcto fue la única que se vio vacía. Es la explicación histórica que el mandato
#: pide conservar, y no se deduce de la cifra nueva.
WHY_THE_OLD_VALUE_WAS_WHAT_IT_WAS = (
    "`gi_bleed` era la única de las seis que comprobaba el nombre del punto por su cuenta, así que fue la única que "
    "**lanzó**; el arnés atrapa la excepción por familia y la asienta como `active: ()` con su `why`. Las otras cinco "
    "no validaban, recibieron en silencio el extremo superior de una región de desarrollo que nadie ha elegido y se "
    "vieron sanas. El resultado publicado es el **inverso** del real.")


def measured_now() -> dict:
    """Las tres cifras, recomprobadas llamando a las tres mediciones. Ninguna se escribe a mano."""
    mechanisms = il.level_4_specific_mechanisms()
    levels = il.the_ten_levels()
    anchorable = il.anchorable_by_the_development_rule()
    return {
        "gi_bleed_active_mechanisms": len(tuple(mechanisms["gi_bleed"]["active"])),
        "families_with_active_mechanisms": int(levels["4_families_with_active_mechanisms"]),
        "reachable_by_the_development_rule": int(anchorable["reachable_by_the_development_rule"]),
        "gi_bleed_is_no_longer_refused": not any(case.startswith("gi_bleed")
                                                 for case in anchorable["refused"]),
        "the_refusals_that_remain": dict(sorted(anchorable["refused"].items())),
        "families_with_no_active_mechanism": tuple(sorted(
            family for family, row in mechanisms.items() if not row["active"])),
    }


def other_figures_that_moved_for_another_cause() -> dict:
    """Las cifras de la MISMA tabla que también se movieron, por el censo de ACS y no por este defecto.

    Se publican aquí para que nadie lea la tabla entera como corregida por el resolvedor de puntos: el censo creciendo
    **no** es una corrección y tampoco una integración nueva.
    """
    levels = il.the_ten_levels()
    published = {"2_anchorable": 20, "3_runs_a_course": 20, "6_cases_with_observables_produced": 21}
    return {
        "cause": "TD-597: el adaptador de ACS pasó de un caso a seis, de modo que el censo creció",
        "document": "docs/PHASE7_INTEGRATION_LEVELS.md §1",
        "figures": {name: {"published": was, "is_now": int(levels[name])}
                    for name, was in sorted(published.items())},
        "is_not_a_correction_of_this_defect": True,
        "is_not_a_new_integration": True,
    }


def build() -> dict:
    """El registro sellado. Cada cifra sale de una llamada, ninguna de un literal."""
    now = measured_now()
    body = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "statement": ("Las tres cifras de los niveles de integración que el resolvedor de puntos de región publicó "
                      "mal, recomprobadas y publicadas como sucesoras. Corrige una MEDICIÓN DEFECTUOSA: no es una "
                      "integración nueva, no certifica nada, no elige ninguna magnitud y no amplía ninguna autoridad."),
        "corrects_a_defective_measurement": True,
        "is_a_new_integration": False,
        "what_it_is_not": ("el incremento NO es trabajo de integración hecho esta noche: la fisiología, los "
                          "adaptadores y las autoridades son los mismos de antes de medir; lo que cambió es que la "
                          "medición dejó de correr sobre un punto que nadie declaró"),
        "cause": {
            "debt": "TD-862",
            "what": ("`_point_index` en `runtime_shadow_families.py` terminaba en `return 0 if point == \"lower\" "
                     "else len(span) - 1`: cualquier nombre no reconocido devolvía el extremo SUPERIOR del tramo"),
            "the_name_that_was_passed": "CENTER_REFERENCE, que es el nombre de un testigo de región y no de un punto",
            "where_it_validated": "en `profile()` 1 de 6 adaptadores; en `writers()`, por donde el punto elige el "
                                  "valor, 0 de 6",
            "the_guard_is_already_integrated": ("`POINT_NAMES` declara los cuatro nombres y `_point_index` lanza ante "
                                                "cualquier otro; los seis sitios se migraron al punto comprometido"),
            "why_the_old_value_was_what_it_was": WHY_THE_OLD_VALUE_WAS_WHAT_IT_WAS,
        },
        "point_names_declared": list(fam.POINT_NAMES),
        "the_point_it_is_measured_on": fam.COMMITTED,
        "superseded_figures": {
            "level_4_specific_mechanisms()::gi_bleed::active": {
                "class": "DEFECTIVE_MEASUREMENT", "was": 0, "is_now": now["gi_bleed_active_mechanisms"],
                "reason": ("la medición no era 0 mecanismos activos: era una excepción asentada como una tupla "
                           "vacía, y el silencio se leyó como una cifra de progreso"),
            },
            "the_ten_levels()::4_families_with_active_mechanisms": {
                "class": "DEFECTIVE_MEASUREMENT", "was": 9, "is_now": now["families_with_active_mechanisms"],
                "reason": "la familia que faltaba es la misma `gi_bleed` que se veía vacía",
            },
            "anchorable_by_the_development_rule()::reachable_by_the_development_rule": {
                "class": "DEFECTIVE_MEASUREMENT", "was": 23, "is_now": now["reachable_by_the_development_rule"],
                "reason": ("`gi_bleed_57m` y `gi_bleed_72f` figuraban en `refused` como `ValueError`, que era el "
                           "rechazo del propio punto y no una llegada no anclable"),
            },
        },
        "the_three_underestimated_the_same_family": "gi_bleed",
        "why_that_matters": ("es la única familia con autoridad viva de desarrollo, de modo que la cifra publicada "
                            "decía lo contrario de lo que pasa en la única familia donde el núcleo manda algo"),
        "rechecked": {
            "how": ("llamando a `level_4_specific_mechanisms()`, `the_ten_levels()` y "
                    "`anchorable_by_the_development_rule()` sobre el árbol de hoy, no copiando el registro de deuda"),
            "candidate": CANDIDATE,
            "measured_now": now,
        },
        "other_figures_that_moved_for_another_cause": other_figures_that_moved_for_another_cause(),
        "the_antecedents_are_not_rewritten": {
            "rule": ("un registro generado es inmutable y una representación nueva es un registro sucesor; "
                     "`docs/revision/` sólo crece y no se borra nada"),
            "where_the_previous_values_live": ANTECEDENTS,
            "why_supersedes_is_null": ("el antecesor no es un registro de `docs/revision/` sino texto publicado y "
                                       "comentarios de módulo, y el contrato exige que `supersedes` nombre un "
                                       "registro ya indexado"),
        },
        "measured_on": {
            "candidate": CANDIDATE,
            "core_version": rs.active_core()["core_version"],
            "core_digest": rs.active_core()["core_digest"],
            "lineage_status": "PHASE2_AMENDMENT_7 sigue CANDIDATE: este registro no la certifica ni la promueve",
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
            "test_integration_levels_analysis.py": hr.file_sha256(ROOT / "test_integration_levels_analysis.py"),
            "test_integration_level_figures_successor.py::declarations": hr.digest_of(
                {"record_id": RECORD_ID, "antecedents": ANTECEDENTS, "candidate": CANDIDATE}),
        },
        supersedes=None,
        source_data={"measured_now": now,
                     "other": other_figures_that_moved_for_another_cause()["figures"]})
    return hr.seal(body)


def write_record() -> str:
    """Escribe el registro. Herramienta: ninguna prueba la llama, y un registro ya escrito con otros bytes NO se
    sobrescribe (el propio `hr.write` lo impide)."""
    return hr.write(RECORD_PATH, build())


# == Las pruebas =================================================================================================

def _stored() -> dict:
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def test_a1_las_tres_cifras_se_recomprueban_aqui_y_no_se_copian():
    """La condición que el encargo pone: recomprobarlas sobre el árbol de hoy antes de publicarlas.

    *[2026-12-31, `TD-1100`]* La segunda cifra pasó de **10** a **11** al registrarse el adaptador del trauma. No es
    una corrección de esta medición --la medición es la misma y el valor de este registro era cierto en su árbol--,
    así que el 11 se publica en un **sucesor** (`PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json`) y aquí se recomprueba
    nombrándolo, que es lo contrario de dejar envejecer el registro callado.
    """
    now = measured_now()
    assert now["gi_bleed_active_mechanisms"] == 53
    assert now["families_with_active_mechanisms"] == 11
    assert now["reachable_by_the_development_rule"] == 25
    assert now["gi_bleed_is_no_longer_refused"] is True
    assert now["families_with_no_active_mechanism"] == ()
    #: *[2026-12-31, `TD-1100`]* Los dos del trauma se suman a los rechazos, y por una razón **distinta** que vale la
    #: pena no promediar: las dos primeras llegan con un ritmo que no es sinusal y la regla de arribo del banco no las
    #: ancla; las dos del trauma **sí** anclan, y lo que las rechaza es que el núcleo **detiene la corrida** --el
    #: sondeo corre 5 minutos SIN tratar y un paciente que pierde 145 mL/min llega a gasto efectivo cero--. Es la
    #: enfermedad, no un defecto del adaptador, y por eso `reachable_by_the_development_rule` sigue en 25 en vez de 27.
    assert now["the_refusals_that_remain"] == {"anaphylaxis_63m_betablocked": "ArrivalNotAnchorable",
                                               "bradycardia_avb3_78f": "ArrivalNotAnchorable",
                                               "trauma_hemothorax_41m": "UnresolvedBoundary",
                                               "trauma_limb_hemorrhage_27m": "UnresolvedBoundary"}


#: Los nombres que **no** son puntos declarados, con los que se prueba la guarda. `CENTER_REFERENCE` es el que el
#: defecto pasaba de verdad; los otros cuatro cubren mayúsculas, vacío y una mayúscula de más.
NOT_POINT_NAMES = ("CENTER_REFERENCE", "LOW", "HIGH", "", "Upper")
#: El censo de **dónde** muerde la guarda, por adaptador registrado y por llamada.
#:
#: *[2026-12-31, `TD-960`: **las diez familias y las tres llamadas**. Antes de centralizar, este censo decía que la
#: guarda mordía sólo en 5 de los 30 cruces --`writers()` en las cuatro familias cuyos escritores leen el punto, y
#: `profile()` en `gi_bleed`, que tenía su propia guarda-- y que en cinco familias el nombre se **ignoraba** porque
#: nada en ellas lo leía. Eso era el residuo que `TD-922` dejó abierto, y el mandato del 2026-12-31 lo cerró con la
#: frontera común (`runtime_shadow_families.require_point`): la validación ya no vive en el resolvedor, sino en las
#: cuarenta llamadas de los diez adaptadores. `IGNORES_THE_NAME` queda **vacío**, y el censo que lo reemplaza es más
#: fuerte, no más flojo. Las tres cifras de `TD-862` (53 / 10 / 25) no se tocaron: `test_a1` las recomprueba igual.]*
#: *[2026-12-31, `TD-1100`]* Las **once**: el adaptador del trauma entró con sus cuatro guardas, así que muerde en
#: las tres llamadas como las otras diez. Si hubiera entrado sin ellas, esta prueba y el censo por AST de
#: `test_adapter_point_contract.py::test_d3` lo dirían.
_GUARDED = ("acs", "anaphylaxis", "asthma", "bradycardia", "gi_bleed", "hypoglycemia", "opioid",
            "pneumonia", "pulmonary_edema", "pulmonary_embolism", "trauma")
GUARD_BITES = {"anchors": _GUARDED, "writers": _GUARDED, "profile": _GUARDED}
IGNORES_THE_NAME = ()


def _accepts(adapter, call: str, name) -> bool:
    """Si esa llamada **acepta** un nombre que no es un punto declarado. Un rechazo por otra razón no cuenta."""
    case = list(adapter.cases)[0]
    try:
        {"profile": lambda: adapter.profile(name), "writers": lambda: adapter.writers(case, name),
         "anchors": lambda: adapter.anchors(case, name)}[call]()
        return True
    except ValueError:
        return False


def test_a2_la_guarda_que_cerro_el_defecto_sigue_fallando_cerrado_donde_el_punto_elige_un_valor():
    """El control que debe disparar, y **dónde** dispara, medido en vez de afirmado en general.

    *[`TD-960`]* La guarda ya no vive sólo en el resolvedor (`_point_index`), donde mordía nada más que allí donde el
    nombre del punto **elegía un valor**: vive en la **frontera común de los adaptadores**, así que muerde en las diez
    familias y en las tres llamadas. Esta prueba fija ese censo: si una familia dejara de rechazar, lo dice en vez de
    pasar por protegida. `test_adapter_point_contract.py` mide lo mismo por categoría y con los controles negativos.
    """
    assert fam.POINT_NAMES == (fam.COMMITTED, "lower", "midpoint", "upper"), fam.POINT_NAMES
    for call, families in GUARD_BITES.items():
        bites = tuple(sorted(family for family, adapter in fam.REGISTERED_ADAPTERS.items()
                             if not any(_accepts(adapter, call, name) for name in NOT_POINT_NAMES)))
        assert bites == tuple(sorted(families)), (call, bites)
    # Las que ignoran el nombre en las TRES llamadas: **ninguna** desde que la frontera es común (`TD-960`).
    ignores = tuple(sorted(family for family, adapter in fam.REGISTERED_ADAPTERS.items()
                           if any(_accepts(adapter, call, name)
                                  for call in ("profile", "writers", "anchors") for name in NOT_POINT_NAMES)))
    assert ignores == IGNORES_THE_NAME, ignores
    # Y el punto declarado no levanta nada en ninguna de las tres llamadas de ninguna familia.
    for family, adapter in fam.REGISTERED_ADAPTERS.items():
        for call in ("profile", "writers", "anchors"):
            assert _accepts(adapter, call, fam.COMMITTED) is True, (family, call)


def test_b1_el_registro_esta_escrito_sellado_y_su_digesto_recomputa():
    stored = _stored()
    assert hr.record_problems(stored) == []
    assert stored["record_digest"] == hr.seal({key: value for key, value in stored.items()
                                               if key != "record_digest"})["record_digest"]
    assert stored["provenance"]["record_id"] == RECORD_ID


def test_b2_el_registro_publica_las_tres_cifras_recomprobadas():
    stored = _stored()
    figures = stored["superseded_figures"]
    assert len(figures) == 3
    assert {row["was"] for row in figures.values()} == {0, 9, 23}
    assert sorted(row["is_now"] for row in figures.values()) == [10, 25, 53]
    for key, row in figures.items():
        assert row["class"] == "DEFECTIVE_MEASUREMENT", key
        assert row["is_now"] != row["was"], key
        assert row["reason"].strip(), key
    assert stored["rechecked"]["measured_now"]["gi_bleed_active_mechanisms"] == 53
    assert stored["rechecked"]["candidate"] == CANDIDATE


def test_b3_el_texto_dice_que_corrige_una_medicion_defectuosa_y_no_una_integracion_nueva():
    """La tercera condición del encargo, y va en el propio registro, no sólo en el informe."""
    stored = _stored()
    assert stored["corrects_a_defective_measurement"] is True
    assert stored["is_a_new_integration"] is False
    assert "no es una integración nueva" in stored["statement"]
    assert "NO es trabajo de integración" in stored["what_it_is_not"]
    assert stored["other_figures_that_moved_for_another_cause"]["is_not_a_new_integration"] is True
    assert stored["other_figures_that_moved_for_another_cause"]["is_not_a_correction_of_this_defect"] is True


def test_b4_los_valores_anteriores_y_su_explicacion_historica_se_conservan():
    stored = _stored()
    kept = stored["the_antecedents_are_not_rewritten"]
    assert set(kept["where_the_previous_values_live"]) == set(ANTECEDENTS)
    for source, row in kept["where_the_previous_values_live"].items():
        assert row["values"] == {"gi_bleed_active_mechanisms": 0, "families_with_active_mechanisms": 9,
                                 "reachable_by_the_development_rule": 23}, source
        antecedent = ROOT / source.split("::")[0]
        assert antecedent.exists(), f"{source}: el antecesor no se borra"
    assert "el silencio se leyó como una cifra de progreso" in stored["cause"]["why_the_old_value_was_what_it_was"] \
        or "inverso" in stored["cause"]["why_the_old_value_was_what_it_was"]
    assert stored["provenance"]["supersedes"] is None
    assert kept["why_supersedes_is_null"].strip()


def test_b5_el_registro_esta_indexado_y_el_indice_no_tiene_problemas():
    assert hr.index_problems() == []
    entry = hr.load_index()["records"][RECORD_PATH.name]
    assert entry["class"] == hr.VERSIONED
    assert entry["file_sha256"] == hr.file_sha256(RECORD_PATH)
    assert (entry["record_id"], entry["record_digest"]) == (RECORD_ID, _stored()["record_digest"])


def test_b6_el_registro_no_certifica_ni_amplia_ninguna_autoridad():
    stored = _stored()
    assert stored["measured_on"]["runtime_authority"] is False
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert "CANDIDATE" in stored["measured_on"]["lineage_status"]
    assert stored["nothing_here_is_clinically_validated"] is True
    assert stored["no_human_review_has_occurred"] is True


def test_b7_si_la_medicion_cambia_hay_un_sucesor_y_no_una_regeneracion():
    """Si la medición cambiara sin un sucesor nuevo, esta prueba lo dice en vez de que el registro envejezca callado.

    *[2026-12-31, `TD-1100`]* Y eso es exactamente lo que pasó. El código generador de este registro incluye el
    digesto de `runtime_shadow_families.py`, que cambió al registrarse el adaptador del trauma, así que
    `same_generating_code` devuelve `False` --y su propia docstring dice que entonces comparar una regeneración con lo
    guardado **no diría nada de ninguno de los dos**--. La respuesta que el contrato manda no es regenerar en el
    sitio: es un **sucesor**, y aquí se exige que exista, que esté indexado y que nombre a éste por su digesto.
    """
    stored = _stored()
    rebuilt = build()
    import test_family_census_figure_successor as newer
    if hr.same_generating_code(stored, rebuilt["provenance"]["generating_code"]):
        assert rebuilt["superseded_figures"] == stored["superseded_figures"]
        assert rebuilt["record_digest"] == stored["record_digest"]
        return
    # El código generador cambió: no se compara una regeneración, se exige el sucesor.
    successor = json.loads(newer.RECORD_PATH.read_text(encoding="utf-8"))
    assert successor["provenance"]["supersedes"]["record"].endswith(RECORD_PATH.name)
    assert successor["provenance"]["supersedes"]["file_sha256"] == hr.file_sha256(RECORD_PATH)
    assert hr.index_problems(ROOT) == []
    # y los bytes de ESTE registro siguen siendo los que el índice fija: nada se reescribió
    assert hr.load_index(ROOT)["records"][RECORD_PATH.name]["file_sha256"] == hr.file_sha256(RECORD_PATH)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{RECORD_PATH}: {write_record()}")
