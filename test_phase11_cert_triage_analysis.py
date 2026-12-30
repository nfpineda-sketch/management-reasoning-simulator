"""Triaje de la certificación técnica de la Enmienda 7: las 124 fallas, agrupadas por causa y con su control.

Capa **de sólo lectura y sólo desarrollo**. No repara nada, no relaja ninguna guarda, no toca `clinical_core/`, el
lector, los baselines ni ningún registro sellado, y no promueve nada: la Enmienda 7 sigue `CANDIDATE` y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Clasificar no certifica.

Qué mide, y con qué control:

* **La puerta del recorrido.** Bajo la vista histórica compuesta (`closure_guard.tree` + la cadena del núcleo vigente),
  el mapa de fuentes que el congelamiento usa se construye con `rglob`. Esa puerta sólo **esconde** los archivos
  propios de la última etapa y devuelve `PosixPath` llanos, así que los archivos que la Enmienda 7 **declara** —los 21
  de la reparación en cascada— se leen con sus bytes **vivos**. Medido: de los 21, los que están en el recorrido leen
  todos los bytes reparados.
* **El control positivo es exacto.** Sustituir en ese mapa los digestos que la propia enmienda declara para esos
  archivos devuelve el digesto de congelamiento de la etapa **al valor sellado**, sin tocar ninguna tolerancia.
* **El control negativo muerde.** Un solo byte distinto en la sustitución, o ceros, dan un digesto distinto: el control
  no es un «siempre verde».
* **La segunda puerta.** `common_untouched` lee `(ROOT / relative).read_bytes()` y, bajo la vista compuesta, declara
  **tocados** exactamente los 15 archivos de cierre que la reparación en cascada nombra.

Fuente de la clasificación: `docs/PHASE11_CERT_TRIAGE.md`.

*[2026-12-30, `TD-762` REPARADA]* Las dos puertas están cerradas y esta capa lo MIDE con los mismos
instrumentos, sin cambiar ninguno: `puerta_del_recorrido()` devuelve 0 declarados con bytes vivos donde daba
14, `control_del_mapa_de_fuentes()["antes"]` es ya el digesto sellado donde daba `21605c1b…`, y
`segunda_puerta()` no declara tocado ningún archivo donde declaraba 15. El control positivo y los dos
negativos se conservan intactos y siguen mordiendo. La CLASIFICACIÓN de las 124 no se toca: es el registro de
la corrida 52653667866 y lo que una reparación cambia es el estado del árbol, no lo que aquella corrida midió.
Reparación: `docs/PHASE11_VIEW_CHAIN.md`.
"""

from __future__ import annotations

import hashlib
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent

#: La corrida de certificación que se triajea: el candidato inmutable y su artefacto.
CORRIDA = {"run": "52653667866", "candidato": "105ad5b31c732b45e7b5808fc6d9caa8115d872a",
           "vista_previa": "PHASE2_AMENDMENT_7", "fragmentos": 4, "faltan": 0,
           "fallas_unicas": 124, "reproducidas_localmente": 124}

#: El árbol base elegido y por qué. Es la cabeza inmediatamente anterior a la apertura de la Enmienda 7, para separar
#: «lo que rompió la enmienda» de «lo que ya estaba roto». No es el de `TD-623`, que midió contra una base posterior.
BASE = {"sha": "498b9c7cb68dc107b5d0b1acacca2a4c5d850790",
        "razon": "padre de 102a9e99, la apertura de la Enmienda 7",
        "limitacion": "los 15 paquetes de etapa NO corren en esa base: la relectura exponencial que la reparación en "
                      "cascada del candidato arregló los deja sin terminar (medido: 200 s sin salida, y 300 s en "
                      "lung_water_reference contra 6,6 s en el candidato)"}

#: Las siete causas. `clase` usa el vocabulario del encargo. `bloquea` dice si la reparación cae en **esta** ruta —la
#: técnica del linaje activo—: una corrida con 0 fallas necesita cerrar las 124, porque una roja es una roja, y lo que
#: separa las tres restantes es que ya estaban decididas como rojas conocidas antes de este encargo.
CAUSAS = {
    "A": {"titulo": "La vista histórica compuesta no lleva las 15 declaraciones de la reparación en cascada",
          "clase": "TD-762 (ampliada)", "pruebas": 109, "bloquea": True,
          "puertas": ("el mapa de fuentes del congelamiento, construido con rglob",
                      "common_untouched, que lee los bytes por nombre"),
          "evidencia": ("90 pasan a verde con el control positivo exacto",
                        "9 más quedan probadas corrigiendo sólo el mapa de fuentes: el digesto del predecesor vuelve "
                        "al sellado y el veredicto de madurez pasa a CLOSED",
                        "10 el control no las puede leer —falsear bytes rompe la prueba de reversión del propio "
                        "paquete— y se atribuyen por el digesto del paquete y por el mensaje idéntico")},
    "B": {"titulo": "La reparación declarada de TD-597 dejó atrás dos mediciones fijadas",
          "clase": "regresión del candidato", "pruebas": 10, "bloquea": True,
          "commit": "1e74fed44f63a1b8dac6e0477664f3fd2e2480d5",
          "evidencia": ("en 085cfd78 las dos mediciones están verdes y en 1e74fed4 las diez fallan",
                        "el adaptador de ACS pasa de un caso con referencia fija a los seis con su propio arribo: el "
                        "censo sube de 10 a 15 casos y acs_70f_left_main deriva distinto",
                        "medido en los dos árboles: l3b_is_at_its_ceiling_in_every_minute True en la base y False en "
                        "el candidato para acs_70f_left_main")},
    "C": {"titulo": "Tres sitios lectores nuevos sin clasificar en el censo del grafo de lectores",
          "clase": "regresión del candidato", "pruebas": 1, "bloquea": True,
          "sitios": ("candidate_lab/bedside.py::<module>", "perfusion_view/grant.py::<module>",
                     "perfusion_view/wiring.py::<text>"),
          "evidencia": ("los lectores vivos siguen en 32, que es lo que la guarda protege",
                        "candidate_lab/ no existe en la base y entra con 6e595f8c")},
    "D": {"titulo": "La guarda de linaje de la quinta fija a la SEXTA como núcleo activo",
          "clase": "regresión del candidato", "pruebas": 1, "bloquea": True,
          "evidencia": ("verde en la base y roja en el candidato",
                        "bajo su propia vista amendment_5_tree la compuerta añade active_core_recomputes y la razón "
                        "nombra a la séptima",
                        "la promoción no la repara: es un pin de etapa, la misma adaptación que pidieron la cuarta y "
                        "la sexta al abrirse una enmienda nueva")},
    "E": {"titulo": "El número de línea fijado de la coordenada compartida", "clase": "previa al candidato",
          "pruebas": 1, "bloquea": False,
          "evidencia": ("falla igual en 498b9c7c, a9332d65, 085cfd78, 1e74fed4 y en el candidato",
                        "clinical_core/derived.py:1400 fijado contra la línea 1431 de hoy; una definición y 16 "
                        "llamadores siguen en pie")},
    "F": {"titulo": "El rincón CENTER_REFERENCE del resolutor de puntos de perfil (TD-660/TD-680)",
          "clase": "regresión del candidato, declarada", "pruebas": 1, "bloquea": False,
          "evidencia": ("verde en la base y roja en el candidato: el «falla cerrado» del resolutor entró con cca6c42b, "
                        "así que el rincón no cambió y sí cambió qué hace el resolutor ante él",
                        "declarada en el registro de deuda; el encargo prohíbe resolver la contradicción")},
    "G": {"titulo": "test_i6[acs] (TD-611)", "clase": "previa al candidato, declarada", "pruebas": 1,
          "bloquea": False,
          "evidencia": ("roja también en la base, con otro mensaje: ahí es un error de reversión de decision_pack.py "
                        "y en el candidato un CoreInvariantError del arribo",)},
}

#: Las clases del encargo que quedaron **vacías**, y por qué. Decirlo es parte del triaje.
CLASES_VACIAS = {
    "ambiental": "las 124 se reproducen localmente, idénticas, en una máquina distinta y con otro reparto: CI las "
                 "partió en cuatro fragmentos y la corrida local usó un solo proceso en orden alfabético",
    "de reproducibilidad u orden": "cada archivo corrido SOLO da exactamente las mismas fallas que en la corrida "
                                   "agrupada, archivo por archivo, en los 28",
    "parada de autoridad declarada": "la compuerta real sólo niega active_core_certified; las 37 pruebas que SÍ se "
                                     "saltan por esa parada son las de test_mechanism_matrix.py sin la vista previa, "
                                     "y la certificación corre con la vista previa justamente para neutralizarla",
}

#: Lo que la vista previa cambia, medido archivo por archivo: 124 con ella y 115 sin ella, y la diferencia son
#: exactamente las 9 de test_mechanism_matrix.py, que sin ella **se saltan** enteras (37 saltadas).
EFECTO_VISTA_PREVIA = {"con": 124, "sin": 115, "archivos_que_cambian": ("test_mechanism_matrix.py",),
                       "saltadas_sin_ella": 37}


def _digesto(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def puerta_del_recorrido() -> dict:
    """Qué bytes devuelve el recorrido del árbol bajo la vista compuesta, para los archivos que la séptima declara."""
    from clinical_core import amendment_7 as a7
    from clinical_core import blood_fluid_calibration as bf
    from clinical_core import closure_guard as cg
    import reader_succession as succession
    from test_core_stage import NEWEST as newest

    patch = _Parche()
    try:
        cg.tree(patch)
        newest.chain(patch)
        succession.install(patch)
        fuentes = bf.freeze_sources()
        propios = [r for r in newest.OWN if r in fuentes]
        vivos, historicos, ausentes = [], [], []
        for relative, sha in sorted(a7.CORE_AT_AMENDMENT_6_MECHANISM.items()):
            if relative not in fuentes:
                ausentes.append(relative)
            elif fuentes[relative] == sha:
                historicos.append(relative)
            else:
                vivos.append(relative)
        return {"propios_de_la_ultima_etapa_en_el_recorrido": propios, "declarados_con_bytes_vivos": vivos,
                "declarados_con_bytes_historicos": historicos, "declarados_fuera_del_recorrido": ausentes}
    finally:
        patch.restore()


def control_del_mapa_de_fuentes() -> dict:
    """Control positivo y negativo sobre el digesto de congelamiento de la etapa de cierre."""
    from clinical_core import amendment_7 as a7
    from clinical_core import closure_guard as cg
    from clinical_core import tone_domain as x1
    import reader_succession as succession
    from test_core_stage import NEWEST as newest
    import test_clinical_core_tone_domain as prueba

    patch = _Parche()
    try:
        cg.tree(patch)
        newest.chain(patch)
        succession.install(patch)
        antes = x1.freeze_digest()
        base = dict(cg._FREEZE_SOURCES())

        def con(mapa):
            patch.setattr(cg, "_FREEZE_SOURCES", lambda: mapa)
            try:
                return x1.freeze_digest()
            finally:
                patch.setattr(cg, "_FREEZE_SOURCES", lambda: base)

        corregido = dict(base)
        for relative, sha in a7.CORE_AT_AMENDMENT_6_MECHANISM.items():
            if relative in corregido:
                corregido[relative] = sha
        positivo = con(corregido)
        casi = dict(corregido)
        una = sorted(r for r in a7.CORE_AT_AMENDMENT_6_MECHANISM if r in casi)[0]
        casi[una] = _digesto(b"un byte distinto")
        negativo = con(casi)
        ceros = con({r: "0" * 64 for r in corregido})
        return {"sellado": prueba.FROZEN_DIGEST, "antes": antes, "control_positivo": positivo,
                "control_negativo_un_archivo": negativo, "control_negativo_ceros": ceros,
                "archivos_sustituidos": sum(1 for r in a7.CORE_AT_AMENDMENT_6_MECHANISM if r in base)}
    finally:
        patch.restore()


def segunda_puerta() -> dict:
    """Qué archivos declara **tocados** la guarda de bytes del cierre, bajo la vista de la segunda enmienda."""
    from clinical_core import amendment_2 as a2
    from clinical_core import amendment_7 as a7
    from test_core_stage import NEWEST as newest

    patch = _Parche()
    try:
        newest.amendment_2_tree(patch)
        cierre = a2.historical_closure_verifies()
        tocados = sorted(cierre["touched"])
        return {"common_untouched": cierre["common_untouched"], "reversal_proven": cierre["reversal_proven"],
                "closure_digest_recomputes": cierre["closure_digest_recomputes"],
                "closure_record_states_it": cierre["closure_record_states_it"], "tocados": tocados,
                "todos_declarados_por_la_septima": all(r in a7.CORE_AT_AMENDMENT_6_MECHANISM for r in tocados)}
    finally:
        patch.restore()


class _Parche:
    """El mismo contrato que `pytest.MonkeyPatch` necesita de las vistas del núcleo, fuera de pytest."""

    def __init__(self) -> None:
        self._undo: list = []

    def setattr(self, target, name, value) -> None:  # noqa: A003
        self._undo.append((target, name, getattr(target, name)))
        setattr(target, name, value)

    def restore(self) -> None:
        for target, name, old in reversed(self._undo):
            setattr(target, name, old)
        self._undo = []


#: Las 124 fallas únicas, cada una con su causa. La partición es exacta: cada identificador aparece una vez
#: y una sola, y la suma de las causas es 124.
CLASIFICACION = {
    # -- A: 109
    "test_clinical_core_asthma_distress_migration.py::test_no_common_file_changed_only_the_two_tuples": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_first_failing_criterion_blocks[path1-4]": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_first_failing_criterion_blocks[path2-7]": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_first_failing_criterion_blocks[path3-8]": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_non_regression": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_package_is_frozen": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_verdict": "A",
    "test_clinical_core_asthma_distress_migration.py::test_the_writer_is_p2s3s_unchanged": "A",
    "test_clinical_core_asthma_migration.py::test_no_common_file_changed_and_the_tuples_differ_only_by_p2s3_entries": "A",
    "test_clinical_core_asthma_migration.py::test_the_closed_packages_are_unchanged": "A",
    "test_clinical_core_asthma_migration.py::test_the_first_failing_criterion_blocks[path2-5]": "A",
    "test_clinical_core_asthma_migration.py::test_the_first_failing_criterion_blocks[path3-7]": "A",
    "test_clinical_core_asthma_migration.py::test_the_package_is_frozen": "A",
    "test_clinical_core_asthma_migration.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_asthma_migration.py::test_the_verdict": "A",
    "test_clinical_core_blood_anchors.py::test_the_document_is_generated_from_the_current_code": "A",
    "test_clinical_core_closure_guard.py::test_each_structural_probe_holds[A18]": "A",
    "test_clinical_core_closure_guard.py::test_each_structural_probe_holds[A19]": "A",
    "test_clinical_core_closure_guard.py::test_the_package_is_frozen": "A",
    "test_clinical_core_closure_guard.py::test_the_predecessor_freeze_digest_still_holds": "A",
    "test_clinical_core_closure_guard.py::test_the_predecessor_record_reproduces_on_its_own_tree": "A",
    "test_clinical_core_closure_guard.py::test_the_readiness_rule_reads_the_reversion_result": "A",
    "test_clinical_core_closure_guard.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_closure_guard.py::test_the_supersession_check_reads_the_artifacts_on_disk": "A",
    "test_clinical_core_distress_closure.py::test_only_the_declared_insertions_differ_from_p2t1": "A",
    "test_clinical_core_distress_closure.py::test_the_first_failing_criterion_blocks[path2-5]": "A",
    "test_clinical_core_distress_closure.py::test_the_non_regression": "A",
    "test_clinical_core_distress_closure.py::test_the_package_is_frozen": "A",
    "test_clinical_core_distress_closure.py::test_the_readiness": "A",
    "test_clinical_core_distress_closure.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_distributive_tone.py::test_only_the_declared_insertions_differ_from_p2v1": "A",
    "test_clinical_core_distributive_tone.py::test_the_p2v1_record_is_reproduced_on_its_tree": "A",
    "test_clinical_core_distributive_tone.py::test_the_package_is_frozen": "A",
    "test_clinical_core_distributive_tone.py::test_the_readiness": "A",
    "test_clinical_core_distributive_tone.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_edema_migration.py::test_no_common_file_changed_and_the_tuples_differ_only_by_p2p1_entries": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[arrival-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[decongestion-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[heart_rate-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[oxygen-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[untreated-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_every_criterion_decides_a_letter[writer-C]": "A",
    "test_clinical_core_edema_migration.py::test_review_the_proof_and_the_extension_decide_their_letters": "A",
    "test_clinical_core_edema_migration.py::test_the_package_is_frozen": "A",
    "test_clinical_core_edema_migration.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_edema_migration.py::test_the_verdict_follows_the_predeclared_rule": "A",
    "test_clinical_core_embolism_migration.py::test_no_common_file_changed_and_the_tuples_differ_only_by_p2q2_entries": "A",
    "test_clinical_core_embolism_migration.py::test_the_package_is_frozen": "A",
    "test_clinical_core_embolism_migration.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_lactate_slice.py::test_the_faculty_document_is_generated_from_the_current_code": "A",
    "test_clinical_core_lung_water_reference.py::test_the_package_is_frozen": "A",
    "test_clinical_core_lung_water_reference.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_opioid_migration.py::test_only_the_declared_files_changed": "A",
    "test_clinical_core_opioid_migration.py::test_the_non_regression": "A",
    "test_clinical_core_opioid_migration.py::test_the_package_is_frozen": "A",
    "test_clinical_core_opioid_migration.py::test_the_readiness": "A",
    "test_clinical_core_opioid_migration.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_oxygenation_link.py::test_only_the_core_and_the_two_tuples_changed": "A",
    "test_clinical_core_oxygenation_link.py::test_the_non_regression": "A",
    "test_clinical_core_oxygenation_link.py::test_the_package_is_frozen": "A",
    "test_clinical_core_oxygenation_link.py::test_the_readiness": "A",
    "test_clinical_core_oxygenation_link.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_respiratory_distress.py::test_only_the_declared_insertions_differ_from_p2s3": "A",
    "test_clinical_core_respiratory_distress.py::test_the_closed_packages_read_the_p2s3_tree": "A",
    "test_clinical_core_respiratory_distress.py::test_the_closed_records_are_reproduced": "A",
    "test_clinical_core_respiratory_distress.py::test_the_first_failing_criterion_blocks[path3-10]": "A",
    "test_clinical_core_respiratory_distress.py::test_the_package_is_frozen": "A",
    "test_clinical_core_respiratory_distress.py::test_the_readiness": "A",
    "test_clinical_core_respiratory_distress.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_respiratory_drive.py::test_the_live_core_is_the_p2p1_core_plus_the_declared_insertions": "A",
    "test_clinical_core_respiratory_drive.py::test_the_package_is_frozen": "A",
    "test_clinical_core_respiratory_drive.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_respiratory_mechanics.py::test_closed_packages_read_the_p2q2_tree": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_core_is_p2q2_plus_the_declared_insertions": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_default_behaviour_is_unchanged": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_first_failing_criterion_blocks[path2-8]": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_package_is_frozen": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_readiness": "A",
    "test_clinical_core_respiratory_mechanics.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_shared_haemorrhage.py::test_the_probe_document_is_generated_from_the_current_code": "A",
    "test_clinical_core_systemic_stress.py::test_only_the_declared_insertions_differ_from_p2u1": "A",
    "test_clinical_core_systemic_stress.py::test_the_carried_debts_are_carried_not_resolved": "A",
    "test_clinical_core_systemic_stress.py::test_the_p2u1_record_is_reproduced_on_its_tree": "A",
    "test_clinical_core_systemic_stress.py::test_the_package_is_frozen": "A",
    "test_clinical_core_systemic_stress.py::test_the_readiness": "A",
    "test_clinical_core_systemic_stress.py::test_the_readiness_rule_reads_only_these_sections_and_the_rest_are_asserted_here": "A",
    "test_clinical_core_systemic_stress.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_tone_domain.py::test_each_structural_probe_holds[X11]": "A",
    "test_clinical_core_tone_domain.py::test_every_criterion_blocks_when_its_own_evidence_fails[path6-6]": "A",
    "test_clinical_core_tone_domain.py::test_every_criterion_blocks_when_its_own_evidence_fails[path7-7]": "A",
    "test_clinical_core_tone_domain.py::test_every_criterion_blocks_when_its_own_evidence_fails[path8-8]": "A",
    "test_clinical_core_tone_domain.py::test_no_historical_digest_is_rewritten": "A",
    "test_clinical_core_tone_domain.py::test_only_the_declared_insertions_differ_from_p2w1": "A",
    "test_clinical_core_tone_domain.py::test_the_p2w1_tree_reads_the_p2w1_files": "A",
    "test_clinical_core_tone_domain.py::test_the_package_is_frozen": "A",
    "test_clinical_core_tone_domain.py::test_the_predecessor_and_every_prior_family_are_exact": "A",
    "test_clinical_core_tone_domain.py::test_the_readiness": "A",
    "test_clinical_core_tone_domain.py::test_the_record_comes_from_the_frozen_package_and_is_reproduced_live": "A",
    "test_clinical_core_tone_domain.py::test_the_supersession_records_preserve_history": "A",
    "test_clinical_core_tone_domain.py::test_the_verdict_rule_does_not_read_the_reversal_proof": "A",
    "test_clinical_core_tone_domain.py::test_x12_computes_course_digests_it_never_compares": "A",
    "test_phase2_amendment_2_mutants.py::test_the_control_run_without_a_mutant_is_green": "A",
    "test_phase2_amendment_2_physiology.py::test_the_stage_still_reconstructs_both_earlier_cores_with_the_physiology_in_place": "A",
    "test_phase2_amendment_artifacts.py::test_a_generated_document_keeps_its_historical_value_and_gains_a_versioned_successor[blood_anchors]": "A",
    "test_phase2_amendment_artifacts.py::test_a_generated_document_keeps_its_historical_value_and_gains_a_versioned_successor[blood_probes]": "A",
    "test_phase2_amendment_artifacts.py::test_a_generated_document_keeps_its_historical_value_and_gains_a_versioned_successor[lactate_slice]": "A",
    "test_phase2_amendment_lineage.py::test_every_closure_freeze_digest_recomputes_under_the_closure_view": "A",
    "test_phase2_amendment_lineage.py::test_the_closure_freeze_digests_have_recorded_successor_values": "A",
    # -- B: 10
    "test_mechanism_matrix.py::test_c2_the_activation_column_is_the_published_measurement_and_not_a_second_one": "B",
    "test_mechanism_matrix.py::test_d2_a_pathway_that_fires_and_reaches_nothing": "B",
    "test_mechanism_matrix.py::test_d6_a_specific_gate_changes_what_that_pathway_writes_and_no_other": "B",
    "test_mechanism_matrix.py::test_d7_the_two_subtractions_do_not_agree_and_that_is_the_point": "B",
    "test_mechanism_matrix.py::test_e3_asthma_oxygen_moves_the_observable_through_no_common_pathway_at_all": "B",
    "test_mechanism_matrix.py::test_e6_the_only_order_that_moves_a_lung_water_pathway_is_the_acs_reperfusion": "B",
    "test_mechanism_matrix.py::test_g3_only_the_haemorrhage_has_both_layers_live_at_once": "B",
    "test_mechanism_matrix.py::test_h1_every_figure_of_measured_is_recomputed": "B",
    "test_phase2_amendment_4_invariance.py::test_every_family_derives_exactly_what_it_derived_before_the_amendment": "B",
    "test_phase2_amendment_4_invariance.py::test_no_case_of_any_family_declares_a_reserve": "B",
    # -- C: 1
    "test_phase3_dormant_guards.py::test_the_reader_graph_is_reproduced_from_the_source": "C",
    # -- D: 1
    "test_phase2_amendment_5_lineage.py::test_d1_el_estado_sale_del_registro_y_hoy_es_certificado_con_su_evidencia": "D",
    # -- E: 1
    "test_mechanism_matrix.py::test_g9_the_shared_coordinate_has_exactly_one_definition_in_the_core": "E",
    # -- F: 1
    "test_phase2_amendment_6_lineage.py::test_b3_el_curso_de_los_dos_pacientes_es_IDENTICO_al_del_arbol_sin_esta_etapa": "F",
    # -- G: 1
    "test_phase2_amendment_5_unset_invariance.py::test_i6_every_family_computes_the_same_thing_in_both_implementations[acs]": "G",
}
