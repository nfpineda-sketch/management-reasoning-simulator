"""Every intentional correction, with its scope, its reason, the versions it affects and its tests.

Faculty instruction of 2026-09-25: a correction is incorporated where it
belongs -- the shared engine, the generation constraints, the checks of
generated cases or the evaluation -- with an explicit scope (general, one
family or one variant) and the regression tests that hold it in place, and it
is kept in the application rather than in a conversation.

This registry is that record, read by code:

* ``test_corrections_registry`` checks that every entry names its scope,
  reason and versions, and that every test it cites exists;
* ``test_hypoglycemia_preservation`` accepts exactly the differences against
  the record of 2026-09-25 that an entry here declares, and nothing else;
* ``catalog_reviews`` reads the entries declared ``cosmetic``: only those
  leave a faculty member's clinical review of a configuration standing when
  its fingerprint changes. Any other change asks for a new review.

``clinical_relevance`` is ``clinical`` (it changes what happens to a patient,
what a case says, or how an encounter is judged), ``cosmetic`` (wording only),
or ``none`` (code organisation with identical behaviour, proved by a test).

``authorised_by`` names the instruction under which the change was made. It
is not a clinical approval of the result: no entry here records anyone's
approval of a clinical parameter or criterion, and none may.
"""

SCOPES = ("general", "family", "variant")
KINDS = ("technical_defect", "clinical_decision_applied", "text", "refactor", "policy")
RELEVANCE = ("clinical", "cosmetic", "none")
INSTRUCTION_2026_09_25 = "Instrucción docente del 2026-09-25 (etapas 0-2 del catálogo de hipoglicemia)"
INSTRUCTION_2026_09_27 = ("Instrucción docente del 2026-09-27 (peso y talla; decisiones A, B y F; "
                          "compatibilidad visual amplia)")
INSTRUCTION_2026_09_26B = ("Instrucción docente del 2026-09-26 (cierre de jugabilidad, unificación de "
                           "recorridos, fidelidad del registro y alcance de la evaluación)")
INSTRUCTION_2026_09_26C = ("Instrucción docente del 2026-09-26 (idioma: un encuentro jugado en español da sus "
                           "documentos en español, uno en inglés en inglés, y lo almacenado se puede ver en "
                           "cualquiera de los dos)")
INSTRUCTION_2026_09_27B = ("Instrucción docente del 2026-09-27 (preparar el borrador en español de los descriptores "
                           "de la rúbrica, para revisión docente antes de usarlo)")
INSTRUCTION_2026_09_27C = ("Instrucción docente del 2026-09-27 (revisión de la traducción de la rúbrica: redacción, "
                           "«indicación» sólo para órdenes clínicas y «orientación» para la ayuda al residente, qué "
                           "cuenta como ayuda al juzgar la autonomía y nota visible D4/D5)")
INSTRUCTION_2026_09_27D = ("Instrucción docente del 2026-09-27 (el idioma del encuentro se fija al iniciarlo y no "
                           "cambia; las pantallas siguen a quien las mira; cada descarga empieza en el idioma del "
                           "encuentro y puede pedirse en el otro)")
INSTRUCTION_2026_09_28 = ("Instrucción docente del 2026-09-28 (ciclo 5 del AI Advisor: activar C14 en los casos "
                          "donde la revisión A–H lo resolvió, dejar acs_54m_inferior sin revisar y corregir KD-01 "
                          "por clase)")
INSTRUCTION_2026_09_28_NIGHT = ("Instrucción docente del 2026-09-28, extensión nocturna del ciclo 5 (59Z y 59BT: "
                                "corregir sólo bugs inequívocos de aislamiento o de persistencia, pequeños, "
                                "reversibles y probados)")
INSTRUCTION_2026_09_28_CYCLE7 = ("Instrucción docente del 2026-09-28, ciclo 7 del AI Advisor (C4 = NO en todo el entorno "
                                 "de observación, C14 NO en acs_54m_inferior, TD-21 con el principio D, TD-26 y C7-06 "
                                 "por clase con el estándar A–J, DF-24 aprobado y DF-23 conservador)")
INSTRUCTION_2026_09_28_CYCLE8 = ("Instrucción docente del 2026-09-28 al cerrar el ciclo 7 (dejar al AI Advisor trabajando en "
                                 "el ciclo 8, con tareas que no requieran mucha aprobación; lo que la requiera, al informe "
                                 "final), sobre la aprobación conceptual de TDFC-1 a 6 y 8 del ciclo 7 (§28)")
INSTRUCTION_2026_09_29_CYCLE9 = ("Instrucción docente del 2026-09-29, ciclo 9 del AI Advisor (endurecimiento previo a la "
                                 "validación externa: TD-39, TD-34, TD-36 y TD-33; DF-20 cerrado sin cambios y las filas "
                                 "TDFC de acs_54m_inferior; la fila 4a de DF-23 si es inequívoca)")
INSTRUCTION_2026_09_29_CLOSING = ("Instrucción docente del 2026-09-29 que cierra el ciclo posterior a V3 (DF-23 filas 6, 7 "
                                  "y 8; el español de acs_70f_left_main; la vía de llegada neutra en hipoglicemia)")
INSTRUCTION_2026_09_29_CYCLE10 = ("Instrucción docente del 2026-09-29 que aprueba la propuesta del ciclo 10 («apruebo "
                                  "todo, incluir todo lo propuesto»), con DC4-F en la opción B mínima")
INSTRUCTION_2026_09_30_PACKET10 = ("Instrucción docente del 2026-09-30 que responde al paquete de decisiones del "
                                   "ciclo 10 (P-01 A, P-06 B, P-10 A como regla técnica de permisos y P-11 B; sin "
                                   "abrir un ciclo nuevo)")
INSTRUCTION_2026_09_30_SECOND = ("Instrucción docente del 2026-09-30, segunda respuesta al paquete del ciclo 10 (P-04 B "
                                 "con condiciones, P-05 D como simplificación explícita, P-06 corregido, P-07 con la "
                                 "75f en vista neutral, R-2 para dos casos, R-3 con C3 parcial y TD-47, R-4 con su "
                                 "terminología y TD-46; sin abrir un ciclo nuevo)")
INSTRUCTION_PREPILOT_CLOSURE = ("Instrucción docente de cierre del paquete prepiloto (2026-10-02): aplicar las "
                               "decisiones D-1 a D-11, TD-56 y TD-59, corregir los bloqueos y verificar el recorrido "
                               "afectado, sin un nuevo ciclo de auditoría ni ampliar el alcance")
INSTRUCTION_PREPILOT_REVIEW = ("Instrucción docente «PRE-PILOT CLINICAL REVIEW», posterior a la segunda respuesta "
                               "del 2026-09-30 (presentar, revisión humana y sólo entonces implementar; sin aprobación "
                               "se implementa sólo una regresión directa, un error de presentación determinista, "
                               "seguridad o integridad de datos, o un cambio ya aprobado)")
INSTRUCTION_2026_09_29_POST_V3 = ("Instrucción docente del 2026-09-29 posterior a V3 (cerrar e implementar las decisiones "
                                  "clínicas analizadas: TEP con D revisada, DC1, POCUS de la HDA, TD-31, DC2–DC5 de "
                                  "hipoglicemia y el texto de acs_70f_left_main; y las decisiones no clínicas de su "
                                  "ampliación)")
INSTRUCTION_2026_10_06_PHASE0 = ("Instrucción del 2026-10-06 «PHASE 0 — PRE-PILOT MEASUREMENT SAFETY» (ledger por "
                                 "orden, envío seguro, tiempo, interrupción por eventos, paro coherente, procedencia, "
                                 "guardas del análisis, batería de aceptación y congelamiento; sin núcleo fisiológico "
                                 "común, sin cambios de puntaje, rúbrica ni D1–D5)")
INSTRUCTION_2026_10_06_PHASE0_CLOSURE = ("Instrucción del 2026-10-06, cierre de la Fase 0 («Phase 0 is APPROVED IN "
                                         "PRINCIPLE»): F0-1 a F0-12 decididas; cerrar la brecha de cobertura de los "
                                         "nombres desconocidos después del lector, paridad de F0-12 si es pequeña y "
                                         "segura, el español de los textos nuevos, prueba de humo en PostgreSQL; "
                                         "commits locales, sin push ni despliegue; sin Fase 1)")
INSTRUCTION_2026_09_28_CYCLE6 = ("Instrucción docente del 2026-09-28, ciclo 6 del AI Advisor (DF-22 por clase, 59O-03 y "
                                 "seguridad de la aclaración, L-F01, L-F04 y sólo las correcciones de DF-23 que "
                                 "cumplen las seis condiciones)")
INSTRUCTION_2026_10_08_B5 = ("Instrucción del 2026-10-08 «FINAL FACULTY DECISIONS + LOCAL IMPLEMENTATION "
                             "AUTHORIZATION» (B-5): implementar en local IG-0 a IG-7 con las decisiones docentes del "
                             "2026-10-07 y 2026-10-08 (relatos 30/30, rúbrica 5/5, TD-84, TD-85, X-1 105/105); "
                             "commits locales, sin push, sin recursos Neon ni Streamlit, sin despliegue, sin GO "
                             "del piloto y sin Fase 1")
INSTRUCTION_2026_10_08_ESP = ("Instrucción del 2026-10-08 «FACULTY DECISIONS — ES-P1 TO ES-P7» (B-5): ES-P1 a "
                              "ES-P4, ES-P6 y ES-P7 aprobados; ES-P5 revisado con su redacción docente exacta; "
                              "ES-P8 a ES-P12 sin implementar hasta la decisión docente; sólo en local, sin push, "
                              "sin despliegue y sin Fase 1")
INSTRUCTION_2026_10_08_ESP8 = ("Instrucción del 2026-10-08 «Faculty now resolves ES-P8 through ES-P13» (B-5): las 15 "
                               "aclaraciones del lector (ES-P8a a ES-P8o), ES-P9, ES-P10a, ES-P10b, ES-P12 y ES-P13 "
                               "aprobadas con su redacción exacta; ES-P11 queda canónico, sin ruta de presentación "
                               "nueva; sin tocar el lector congelado; sólo en local, sin push, sin despliegue y sin "
                               "Fase 1")
INSTRUCTION_2026_10_15_PREPHASE1 = ("Instrucción del 2026-10-15 para crear prephase1-closure-v1 desde "
                                           "9abe6e58, corregir E2b y E1 y cerrar la gobernanza del lector y de "
                                           "los textos identificados, sin tocar pilot-residents-v1 hasta una "
                                           "autorización posterior")
INSTRUCTION_2026_10_17_WORKSPACE_FRAGMENT = ("Instrucción del 2026-10-17 para aplicar el patrón que pasó "
                                                "la reproducción mínima hosted: un único fragmento nombrado para "
                                                "todo el workspace del encuentro, desde b21c345, sin tocar "
                                                "pilot-residents-v1 hasta nueva autorización")
INSTRUCTION_2026_11_20_TARGET_ORDER = ("Instrucción docente del 2026-11-20 (FD-NR-05, ratificación del control manual de "
                                      "tasa de norepinefrina: el defecto heredado «objetivo como tasa» se reproduce, rastrea "
                                      "y repara antes de tocar la frontera de la sombra)")

INSTRUCTION_2026_11_20_TARGET_SOURCE = ("Instrucción docente del 2026-11-20 (FD-TARGET-01 a FD-TARGET-11: «objetivo fisiológico ≠ tasa de fármaco» reparado en la fuente, "
                                        "con el levantamiento acotado del congelamiento del lector y el segundo cerrojo conservado como defensa en profundidad)")

INSTRUCTION_2026_11_21_ORDER_SAFETY = ("Instrucción docente del 2026-11-21 (FD-ORDER-01 a FD-ORDER-11: endurecimiento final de la seguridad de las órdenes vasoactivas —unidad compatible, una tasa y una "
                                       "suspensión por fármaco, «/min» que no es duración, «restart»/«continue» sin tasa, la barrera posterior que lee rate_mcg_min y la respuesta numérica—, "
                                       "con el levantamiento acotado del congelamiento del lector por segunda vez)")

INSTRUCTION_2026_12_21_AMENDMENT_5 = ("Instrucción docente del 2026-12-21 (mandato de la Enmienda 5: resolver una a una las pruebas de linaje y evidencia histórica, "
                                      "sin asumirlas mecánicas, preservando sus garantías, y ejecutar pruebas de invariancia sobre perfiles UNSET)")

CORRECTIONS = (
    {
        "id": "C-2026-09-25-01",
        "date": "2026-09-25",
        "title": "Las tres variantes de hipoglicemia se expresan mediante el catálogo",
        "scope": {"level": "family", "family": "hypoglycemia"},
        "kind": "refactor",
        "reason": ("Una sola fuente para las banderas del motor, las pistas descubribles y las declaraciones de "
                   "evaluación, en vez de datos repetidos a mano en el banco y en las declaraciones."),
        "authorised_by": INSTRUCTION_2026_09_25,
        "affects": {"modules": ["hypoglycemia_catalog", "case_catalog", "clinical_cases", "case_assessment_bank"],
                    "versions": {"catalog": {"from": None, "to": "hypoglycemia 1.0.0"}}},
        "clinical_relevance": "none",
        "tests": ["test_hypoglycemia_preservation.py::test_bank_cases_match_the_record_except_declared_corrections",
                  "test_hypoglycemia_preservation.py::test_every_trajectory_matches_the_record_except_declared_corrections",
                  "test_hypoglycemia_catalog.py::test_the_bank_is_three_configurations_of_the_catalogue"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-25-02",
        "date": "2026-09-25",
        "title": "Umbrales de conciencia y pistas del mecanismo de glucosa en un solo lugar",
        "scope": {"level": "general"},
        "kind": "refactor",
        "reason": ("Los umbrales de conciencia estaban escritos en el motor del banco y las pistas de "
                   "descubribilidad en la compuerta de los casos generados; ahora ambos leen glucose_rescue y "
                   "case_cues, y el catálogo deriva de ahí sus bandas de gravedad."),
        "authorised_by": INSTRUCTION_2026_09_25,
        "affects": {"modules": ["glucose_rescue", "family_engine", "generated_metabolic_consistency", "case_cues"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_hypoglycemia_preservation.py::test_every_trajectory_matches_the_record_except_declared_corrections",
                  "test_generated_metabolic.py::test_a_declared_sulfonylurea_must_be_in_the_medicines",
                  "test_hypoglycemia_catalog.py::test_the_severity_bands_are_the_engine_thresholds"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-25-03",
        "date": "2026-09-25",
        "title": "El foco docente de hypoglycemia_54m_thiamine contradecía la decisión 8",
        "scope": {"level": "variant", "variants": ["hypoglycemia_54m_thiamine"]},
        "kind": "text",
        "reason": ("'Correct the glucose without precipitating an encephalopathy' y la pregunta 'Which treatment "
                   "did the glucose itself make urgent?' suponían que la glucosa precipita una encefalopatía, lo que "
                   "la decisión docente 8 (2026-09-21) retiró del motor. El foco ahora pone primero reconocer y "
                   "corregir la hipoglicemia y comprobar que subió, y la tiamina como segundo objetivo."),
        "authorised_by": "Instrucción docente del 2026-09-25, punto 5",
        "affects": {"modules": ["hypoglycemia_catalog"], "versions": {"catalog": {"from": None, "to": "hypoglycemia 1.0.0"}}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_catalog.py::test_no_text_of_the_family_says_glucose_precipitates_an_encephalopathy",
                  "test_hypoglycemia_preservation.py::test_bank_cases_match_the_record_except_declared_corrections"],
        "preservation": {"variant": "hypoglycemia_54m_thiamine",
                         "variant_fields": ["/faculty/management_focus", "/faculty/review_questions"]},
    },
    {
        "id": "C-2026-09-25-04",
        "date": "2026-09-25",
        "title": "Lo que la vía fallida agrega al texto docente de cada caso",
        "scope": {"level": "family", "family": "hypoglycemia",
                  "applies_to": "configuraciones con vía fallida"},
        "kind": "text",
        "reason": ("Una vía fallida es parte de lo que el caso enseña: el hallazgo, una frase del foco y una "
                   "pregunta de revisión la nombran, se derive la configuración de donde se derive."),
        "authorised_by": INSTRUCTION_2026_09_25,
        "affects": {"modules": ["hypoglycemia_catalog"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_catalog.py::test_a_failed_line_is_named_in_the_faculty_text",
                  "test_hypoglycemia_preservation.py::test_bank_cases_match_the_record_except_declared_corrections"],
        "preservation": {"variant": "hypoglycemia_54m_thiamine",
                         "variant_fields": ["/faculty/discriminating_findings", "/faculty/management_focus",
                                            "/faculty/review_questions"]},
    },
    {
        "id": "C-2026-09-25-05",
        "date": "2026-09-25",
        "title": "hypo_no_thiamine deja de ser un evento crítico; nueva versión de las declaraciones (cobertura 1.1)",
        "scope": {"level": "family", "family": "hypoglycemia",
                  "applies_to": "configuraciones con déficit de tiamina o vía fallida; en el banco, hypoglycemia_54m_thiamine"},
        "kind": "clinical_decision_applied",
        "reason": ("Instrucción docente: el objetivo principal es reconocer y corregir la hipoglicemia, comprobar la "
                   "respuesta y, si no responde, revisar la vía y la entrega efectiva; recordar la tiamina es "
                   "secundario y su omisión aislada no es un evento crítico. La definición vigente la trataba como "
                   "omisión crítica (resta 3 puntos si se confirma) en D3. En la versión 1.1 la tiamina es una "
                   "expectativa secundaria de D3 y la vía fallida una oportunidad de D4, sin evento nuevo. Las "
                   "evaluaciones hechas con 1.0 no se modifican: sus encuentros se juzgan con la base congelada o "
                   "con la instantánea 1.0 (evaluation_basis). La elección del siguiente desafío, que cuenta las "
                   "situaciones críticas nunca vistas (challenge_targeting), ofrece una menos en R1-06 y R1-07."),
        "authorised_by": "Instrucción docente del 2026-09-25, puntos 4 y 5",
        "affects": {"modules": ["hypoglycemia_catalog", "case_assessment_bank", "case_assessment"],
                    "versions": {"coverage": {"from": "1.0", "to": "1.1"}}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_catalog.py::test_thiamine_is_a_second_objective_and_not_a_critical_event",
                  "test_hypoglycemia_catalog.py::test_a_failed_line_is_an_opportunity_and_not_a_new_event",
                  "test_evaluation_basis.py::test_an_encounter_judged_under_1_0_keeps_hypo_no_thiamine",
                  "test_the_next_challenge_targets_what_is_unmet.py::test_what_is_unmet_shrinks_as_situations_are_met"],
        "preservation": {"variant": "hypoglycemia_54m_thiamine", "declaration": "new_version"},
    },
    {
        "id": "C-2026-09-25-06",
        "date": "2026-09-25",
        "title": "Abrir la rúbrica o el análisis de un caso generado no interrumpe el circuito",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Un caso generado se identifica 'AI-…'; case_assessment lanzaba CoverageError y nadie la "
                   "capturaba en la rúbrica, el tamizaje, la propuesta ni la revisión de la historia. Ahora cada "
                   "registro resuelve un estado (generado sin declaraciones, identificador inválido, registro "
                   "dañado…) y se informa su limitación sin inventar cobertura, eventos ni puntajes."),
        "authorised_by": "Instrucción docente del 2026-09-25, punto 7",
        "affects": {"modules": ["evaluation_basis", "rubric_screening", "rubric_analysis", "rubric_store",
                                "rubric_portal", "history_review"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_evaluation_basis.py::test_a_generated_case_is_read_without_declarations_and_without_error",
                  "test_evaluation_basis.py::test_an_invalid_identifier_and_a_corrupt_record_are_told_apart",
                  "test_generated_case_evaluation.py::test_the_rubric_circuit_reads_a_generated_encounter"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-25-07",
        "date": "2026-09-25",
        "title": "Las declaraciones de evaluación se congelan con cada encuentro",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Los análisis leían las declaraciones vigentes del código: un cambio posterior cambiaba en "
                   "silencio cómo se juzgaba un encuentro anterior. Cada encuentro nuevo guarda una copia "
                   "versionada; los anteriores se juzgan con la instantánea 1.0 y lo dicen; una reevaluación con "
                   "criterios nuevos es explícita, con motivo, y conserva la anterior."),
        "authorised_by": "Instrucción docente del 2026-09-25, punto 8",
        "affects": {"modules": ["evaluation_basis", "curriculum_runtime", "rubric_analysis", "rubric_screening",
                                "rubric_store", "history_review"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_evaluation_basis.py::test_a_new_encounter_carries_its_own_frozen_declarations",
                  "test_evaluation_basis.py::test_a_later_change_does_not_change_how_a_frozen_encounter_is_judged",
                  "test_evaluation_basis.py::test_a_reevaluation_is_explicit_and_keeps_the_original"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-25-08",
        "date": "2026-09-25",
        "title": "Sin configuración explícita, sólo el administrador inicia una generación libre",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Instrucción docente: mantener la generación libre restringida al sandbox del administrador "
                   "durante esta etapa. Antes, una aplicación sin MRS_PAID_GENERATION la abría a todas las cuentas. "
                   "Ahora las demás cuentas inician un caso del banco (o el caso guardado de B1) y conservan lo que "
                   "MRS_PAID_GENERATION les permite, la imagen del paciente incluida: la regla B1 no cambió. "
                   "MRS_FREE_GENERATION=all la reabre de forma explícita, nunca más allá de B1 ni del modo sin "
                   "conexión."),
        "authorised_by": "Instrucción docente del 2026-09-25 (entrega esperada)",
        "affects": {"modules": ["offline_cases"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_paid_generation_gate.py::test_free_generation_stays_in_the_administrator_s_sandbox",
                  "test_paid_generation_gate.py::test_free_generation_never_opens_what_the_paid_rule_closes",
                  "test_paid_generation_gate.py::test_admin_only_lets_the_administrator_through"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-25-09",
        "date": "2026-09-25",
        "title": "El lector: la infusión al 10 % en español y la glucosa escrita como solución",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Hallado en las verificaciones focalizadas del lector: 'inicio infusión de dextrosa al 10% a "
                   "100 mL/h' se leía como un bolo de 10 g (10 % de 100 mL), 'SG 10% a 100 ml/h' y 'Suero "
                   "glucosado al 10%...' no se reconocían, y 'D50 50 mL IV' o 'Dextrosa al 50% 50 mL EV' se "
                   "perdían sin aviso. Ahora son la infusión y la ampolla que dicen ser. Las brechas que quedan "
                   "están listadas y probadas como fallas esperadas."),
        "authorised_by": "Instrucción docente del 2026-09-25, punto 6",
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_reader.py::test_the_ten_percent_infusion",
                  "test_hypoglycemia_reader.py::test_the_ampoule",
                  "test_hypoglycemia_reader.py::test_known_gaps_of_the_reader"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-01",
        "date": "2026-09-26",
        "title": "El panel de la rúbrica conserva sus botones, la telaraña su etiqueta superior y el rechazo nombra el evento",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Visto en la app de desarrollo al revisar un encuentro de la tanda: copias atenuadas de «Save "
                   "draft» y «Confirm assessment» bajo el rechazo (cada dominio «no evaluable» agrega un campo y la "
                   "fila de botones cambiaba de lugar entre recargas), «Severity» cortada por el borde del dibujo, "
                   "y un rechazo que no decía qué evento. La regla no cambió: confirmar un evento que el registro "
                   "contradice exige un motivo escrito."),
        "authorised_by": "Instrucción docente del 2026-09-26 (captura del panel de rúbrica)",
        "affects": {"modules": ["rubric_portal", "rubric_radar", "rubric_store"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_rubric_portal.py::test_the_buttons_keep_their_place_while_domains_change",
                  "test_rubric_radar.py::test_the_label_at_the_top_is_inside_the_drawing",
                  "test_the_record_settles_what_it_can.py::test_confirming_an_event_the_record_contradicts_needs_a_written_reason"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-02",
        "date": "2026-09-26",
        "title": "«My progress» reconstruye el Management Trace del residente desde el análisis guardado",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Escenario 1 de la tanda: «No AI reading of this encounter was saved» junto a un análisis "
                   "guardado y válido. El portal del residente comprobaba el análisis contra el registro completo "
                   "y no contra la evidencia congelada con que se escribió y guardó."),
        "authorised_by": "Instrucción docente del 2026-09-26 (pendientes técnicos durante la noche)",
        "affects": {"modules": ["resident_portal"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_resident_gets_their_management_trace.py::test_my_progress_rebuilds_the_saved_management_trace",
                  "test_the_resident_gets_their_management_trace.py::test_an_encounter_without_a_saved_analysis_still_says_so"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-03",
        "date": "2026-09-26",
        "title": "El lector: órdenes de glucosa, vías e interconsultas escritas como en una ficha",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Brechas técnicas de las verificaciones focalizadas del lector, sin decisión clínica: «Glucosa "
                   "capilar», «Nueva vía venosa» y «2 VVP» sin verbo se perdían; «Bolo de…» se devolvía como "
                   "ilegible; «glucosado» no nombraba el agente; «2 ampollas de glucosado al 30%» se perdía sin "
                   "aviso y «2 ampollas… 20 mL cada una» se leía como una; «suero glucosado al 5% a 100 mL/h» se "
                   "leía como la infusión al 10 % y ahora queda indicado, sin efecto modelado (decisión 3); "
                   "«Consulto a endocrinología» preguntaba qué especialista. Las etiquetas de interconsulta se leen "
                   "en español. Quedan como brechas la vía intraósea (DC3) y revisar la vía (DC2)."),
        "authorised_by": "Instrucción docente del 2026-09-26 (pendientes técnicos durante la noche)",
        "affects": {"modules": ["family_parser", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_reader.py::test_orders_written_as_on_a_chart",
                  "test_hypoglycemia_reader.py::test_a_line_the_patient_has_is_not_an_order_for_a_new_one",
                  "test_hypoglycemia_reader.py::test_glucose_written_as_a_bolus_or_by_the_ampoule",
                  "test_hypoglycemia_reader.py::test_ampoules_with_no_volume_are_an_order_whose_dose_is_asked_for",
                  "test_hypoglycemia_reader.py::test_ampoules_whose_volume_may_be_the_total_or_each_ask_for_the_total",
                  "test_hypoglycemia_reader.py::test_a_glucose_infusion_the_engine_does_not_run_is_recorded_not_converted",
                  "test_hypoglycemia_reader.py::test_the_rest_of_the_submission_runs_beside_an_infusion_that_is_not_modelled",
                  "test_presentation_language.py::test_a_consult_reads_in_spanish_whatever_the_service"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-04",
        "date": "2026-09-26",
        "title": "La página docente pregunta menos a la base: de 20 a 12 transacciones por cambio en la rúbrica",
        "scope": {"level": "general"},
        "kind": "refactor",
        "reason": ("Cada recarga de Streamlit construye de nuevo cada almacén, y cada uno volvía a ejecutar sus "
                   "CREATE TABLE IF NOT EXISTS; el panel de rúbrica y el contexto de asistencia leían dos veces el "
                   "mismo historial. Con la base remota de la app de desarrollo eso era la mayor parte de la "
                   "espera entre un cambio y la página asentada. Ahora cada almacén crea o migra sus tablas una vez "
                   "por proceso y por base (una base SQLite nueva o vacía se vuelve a revisar), y cada historial se "
                   "lee una vez. Mismo comportamiento: medido en local con un registro del ensayo, 20 → 12."),
        "authorised_by": "Instrucción docente del 2026-09-26 (reducir las transacciones de la página docente)",
        "affects": {"modules": ["account_store", "rubric_store", "progress_store", "resident_profile",
                                "faculty_analysis_store", "encounter_context", "management_trace_store",
                                "catalog_reviews", "encounter_directives", "rubric_portal", "faculty_portal"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_faculty_page_asks_the_database_less.py::test_a_store_creates_its_tables_once_per_database",
                  "test_the_faculty_page_asks_the_database_less.py::test_another_database_still_gets_its_tables",
                  "test_the_faculty_page_asks_the_database_less.py::test_a_database_made_again_at_the_same_path_gets_its_tables_again",
                  "test_the_faculty_page_asks_the_database_less.py::test_the_rubric_panel_reads_its_revisions_once_per_rerun",
                  "test_progress_store.py::test_existing_confirmation_migrates_before_same_second_continued_evidence"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-05",
        "date": "2026-09-26",
        "title": "La sala pagaba la imagen del paciente aunque la regla B1 negara el gasto a ese rol",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("El lanzamiento retiene la clave de la imagen a un rol que la regla de gasto (B1) no autoriza "
                   "y a un caso abierto para revisión clínica, pero la sala leía la clave por su cuenta y generaba "
                   "igual. Ahora la sala sigue la misma regla que el lanzamiento, en los dos caminos (banco de "
                   "imágenes y fotografías de sesión); lo ya guardado en el banco se sigue mostrando."),
        "authorised_by": "Instrucción docente del 2026-09-26 (sistema de imágenes estáticas)",
        "affects": {"modules": ["clinical_scene", "image_scene"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_room_shows_the_bank.py::test_11_a_role_the_paid_gate_refuses_is_never_charged_but_sees_what_is_saved",
                  "test_the_room_shows_the_bank.py::test_the_session_only_room_follows_the_paid_gate_too"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-06",
        "date": "2026-09-26",
        "title": "Banco persistente de imágenes del paciente: misma persona, estado actual, gasto con tope",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La fotografía vivía sólo en la memoria de una sesión del navegador: una recarga, una "
                   "reanudación o un reinicio pagaban una imagen nueva de otra persona, y la foto PNG de ~2 MB "
                   "viajaba dentro del HTML del monitor, 2,6 MB por cada orden (medido en un navegador real). "
                   "Ahora, con la base de cuentas: identidades sintéticas elegidas por compatibilidad y novedad, "
                   "cada estado editado desde el ancla de esa persona, una sola solicitud por persona y estado, "
                   "presupuesto reservado antes de cada llamada, fallas y respuestas tardías guardadas sin "
                   "mostrarse fuera de su estado, y lo que la sala mostró queda con el encuentro. La foto viaja "
                   "como WebP en un elemento propio: 20 KB por orden. No cambia la fisiología, la evaluación, "
                   "las cuatro categorías ni los PDF."),
        "authorised_by": "Instrucción docente del 2026-09-26 (sistema de imágenes estáticas)",
        "affects": {"modules": ["image_bank", "image_broker", "image_scene", "image_selection", "image_identities",
                                "image_pricing", "image_pack", "image_bank_portal", "clinical_scene",
                                "resuscitation_room", "patient_appearance", "scene_repair", "curriculum_runtime",
                                "faculty_portal"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_image_bank.py::test_a_saved_image_is_shown_again_without_any_call_even_after_a_restart",
                  "test_the_image_bank.py::test_two_states_asked_for_at_once_share_one_first_photograph",
                  "test_the_room_shows_the_bank.py::test_6_a_reload_shows_the_same_person_from_the_database_without_a_call",
                  "test_the_room_shows_the_bank.py::test_4_a_state_change_during_a_request_never_shows_the_earlier_state",
                  "test_the_room_shows_the_bank.py::test_the_overlay_carries_no_image_bytes_and_the_photograph_element_depends_only_on_the_photograph"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-07",
        "date": "2026-09-26",
        "title": "La línea del presupuesto de imágenes se leía como una fórmula en el panel docente",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Streamlit lee como fórmula el texto entre dos signos de dólar, y la línea «committed US$2.50 "
                   "of US$10.00 (…)» del banco de imágenes aparecía en el navegador como «US2.50ofUS10.00…» en "
                   "cursiva matemática (visto en una copia local de la app con el mismo código y el mismo "
                   "paquete). Ahora cada signo de dólar va escapado. Sólo cambia cómo se ve la línea; las cifras "
                   "y el registro de gasto son los mismos."),
        "authorised_by": "Instrucción docente del 2026-09-26 (sistema de imágenes estáticas; revisar la app tras reiniciarla)",
        "affects": {"modules": ["image_bank_portal"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_image_bank_portal.py::test_the_budget_line_shows_dollars_not_a_formula"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-08",
        "date": "2026-09-26",
        "title": "Con la barra lateral abierta, la sala del encuentro quedaba en parte debajo de ella",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Las capas de la sala (fotografía, monitor, notas y consola) están fijas a la ventana desde el "
                   "2026-09-21, y la barra lateral de Streamlit, abierta por defecto en un computador (300 px), "
                   "tapaba su borde izquierdo: el minuto y el comienzo de la nota sobre lo que la fotografía no "
                   "permite ver. Ahora se fijan al área principal, que empieza donde termina la barra, sea cual sea "
                   "su ancho; con la barra cerrada y en un teléfono, donde la barra se abre encima, la sala queda "
                   "igual. Visto en un navegador real sobre una copia local (1400, 1280 y 1024 px de ancho y un "
                   "teléfono). No cambia qué se muestra, sólo dónde."),
        "authorised_by": "Instrucción docente del 2026-09-26 («sí, corrige lo de la barra lateral»)",
        "affects": {"modules": ["clinical_scene"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_clinical_scene.py::test_an_open_sidebar_covers_none_of_the_room"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-09",
        "date": "2026-09-26",
        "title": "Imágenes del paciente: las decisiones aprobadas por el docente, y sin gasto en lo que ya falló",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Decisiones aprobadas el 2026-09-26. (5) Las revisiones visual y clínica aprobadas habilitan una "
                   "foto que el revisor automático rechazó; nunca levantan la exclusión de una persona. (7) Sudor "
                   "leve, palidez leve y esfuerzo levemente aumentado se dibujan como su basal y comparten foto; la "
                   "sala dice al lado lo que la foto no muestra. (8) MRS_IMAGE_REQUIRE_REVIEW exige ambas "
                   "revisiones antes de mostrar una foto (para producción). (10) Sin base de cuentas no se paga "
                   "ninguna foto. (3) El equipo de pared no conectado no es tratamiento para el revisor. Además, "
                   "por la instrucción de evitar gastos que terminan en rechazo, no se piden la mascarilla de "
                   "reservorio ni el sudor marcado en piel oscura. Las aprobaciones del docente viajan en el "
                   "paquete, a nombre de su cuenta y con nota de quién las registró."),
        "authorised_by": "Instrucción docente del 2026-09-26 (decisiones de imágenes «Aprobado»; aprobación de las 7 fotos)",
        "affects": {"modules": ["image_bank", "image_selection", "image_broker", "image_scene", "image_pack",
                                "image_consistency", "clinical_scene", "image_bank_portal", "app"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_image_bank.py::test_approved_reviews_enable_a_photograph_the_screen_rejected_and_nothing_else_does",
                  "test_the_image_bank.py::test_mild_findings_share_the_photograph_of_their_baseline_and_are_named_beside_it",
                  "test_the_image_bank.py::test_a_state_known_to_fail_is_never_paid_for",
                  "test_the_image_bank.py::test_pack_approvals_are_recorded_once_under_the_account_they_name",
                  "test_the_room_shows_the_bank.py::test_with_review_required_only_a_photograph_a_person_approved_is_shown",
                  "test_scene_pipeline.py::test_without_an_account_database_no_picture_is_paid_for"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-10",
        "date": "2026-09-26",
        "title": "Imágenes del paciente: contextura corporal realista, que sigue el peso del caso",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Las 30 personas del banco se dibujaban delgadas o atléticas, cuando la mayoría de los adultos "
                   "de Cleveland y Santiago tiene sobrepeso u obesidad (NHANES 2021-23, CDC 2022, ENS 2016-17). "
                   "Identidades 1.1: la contextura es una dimensión propia (normal, sobrepeso, obesidad, obesidad "
                   "severa) nombrada en el prompt con palabras clínicas y respetuosas; diez personas nuevas; 55% "
                   "con sobrepeso u obesidad, repartidas en todos los tonos. La contextura sigue el peso del caso: "
                   "un caso sin peso, que el motor calcula a 70 kg, sólo muestra contextura normal o sobrepeso. "
                   "Las personas ya fotografiadas no cambian."),
        "authorised_by": "Instrucción docente del 2026-09-26 («creo que todos se ven demasiado atléticos»)",
        "affects": {"modules": ["image_identities", "image_arrivals"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_image_identities.py::test_a_case_without_a_weight_shows_only_a_body_that_could_weigh_the_engines_70_kg",
                  "test_image_identities.py::test_only_a_plain_contradiction_excludes_and_the_ranges_guide_the_choice",
                  "test_image_identities.py::test_the_bank_is_no_longer_all_slim_and_heavier_bodies_span_every_tone"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-11",
        "date": "2026-09-26",
        "title": "El desnivel real/ideal deja de preguntar por sí solo; la convención se registra como pendiente",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Punto 1 de la instrucción: el umbral real ≥ 1,30 × ideal no es una barrera general. Sin tipo de "
                   "peso nombrado ni regla acordada, la dosis corre sobre el peso real de la ficha y el registro "
                   "declara la convención y que el tipo de peso del fármaco es una decisión clínica pendiente "
                   "(weight_convention_pending). Una elección explícita se reutiliza sólo para el mismo fármaco y "
                   "clase de orden. Los encuentros de la primera revisión del sello (2026-09-27) conservan su "
                   "pregunta, para que lo guardado se reproduzca igual; el sello nuevo es 2026-09-27.2. Con las "
                   "reglas vigentes, una orden nueva completa reemplaza a la retenida en vez de repetir la pregunta."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["patient_body", "weight_based_doses", "pending_family_orders", "tanda20",
                                "tanda20_en"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_the_weight_gap_alone_is_not_a_question_and_the_convention_is_recorded",
                  "test_weight_and_height.py::test_an_encounter_of_the_first_revision_still_asks_as_it_did",
                  "test_doses_by_solution_and_by_weight.py::test_the_weight_gap_no_longer_asks_and_the_convention_is_recorded",
                  "test_doses_by_solution_and_by_weight.py::test_an_encounter_of_the_first_revision_still_asks_the_weight_type"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-12",
        "date": "2026-09-26",
        "title": "Los casos generados registran talla y origen del cuerpo (esquema v4): un recorrido, una interpretación",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Punto 2: el esquema de generación exige peso Y talla con cómo se obtuvo cada uno, y una "
                   "verosimilitud estructural (IMC 13-70). patient_body lee esos campos planos, así que la ficha, "
                   "los tipos de peso y el Vt por kilo funcionan igual en casos del banco y generados. Un caso "
                   "generado antes de v4 conserva su versión histórica: sólo peso, talla no registrada, y un tipo "
                   "de peso que la necesite pregunta por el dato faltante sin inventarlo."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["generated_case_schema", "generated_case", "patient_body"],
                    "versions": {"generated_case_schema": {"from": "mrs.generated.case.v3",
                                                           "to": "mrs.generated.case.v4"}}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_a_generated_case_records_the_same_body_data_a_bank_case_does",
                  "test_weight_and_height.py::test_a_case_generated_before_v4_keeps_its_historical_reading"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-13",
        "date": "2026-09-26",
        "title": "«The history you took» vuelve al documento del residente por el recorrido real",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La carga de análisis nunca lleva `session`, así que history_review no encontraba eventos y la "
                   "sección no se mostraba en producción; la prueba lo ocultaba inyectando `session` a mano. Ahora "
                   "history_review lee también los `encounter_events` congelados que la carga sí lleva, la carga "
                   "nombra su caso (authored_case_id, excluido de la huella: los análisis guardados siguen "
                   "válidos), y la prueba construye la carga por el mismo camino que producción."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["history_review", "management_trace_store", "management_trace_report"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_history_is_part_of_the_record.py::test_the_learner_sees_what_they_asked_and_what_they_did_not",
                  "test_history_is_part_of_the_record.py::test_the_learner_who_asked_nothing_is_told_so_plainly",
                  "test_history_is_part_of_the_record.py::test_a_topic_that_was_asked_about_is_not_listed_as_unasked"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-14",
        "date": "2026-09-26",
        "title": "Fentanilo en microgramos: rango propio, etiqueta en mcg y equivalencia declarada",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("El rango de morfina (0,5-30 mg) rechazaba toda dosis habitual de fentanilo (50-100 mcg) y "
                   "cualquier fentanilo por kilo. Ahora el fentanilo tiene su propio rango (10-500 mcg, guardado en "
                   "mg), la etiqueta y el mensaje hablan en microgramos, la orden por kilo conserva su escritura "
                   "(«1 mcg/kg»), y el factor de equivalencia aplica lo que el propio código declaraba (100 mcg ≈ "
                   "10 mg de morfina): el ×10 anterior era un décimo de su enunciado y ninguna orden realista lo "
                   "ejerció, porque el rango las rechazaba antes."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["family_engine", "family_parser", "weight_based_doses"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_fentanyl_doses_are_read_written_and_bounded_in_micrograms",
                  "test_weight_and_height.py::test_a_fentanyl_dose_becomes_its_stated_morphine_equivalence"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-15",
        "date": "2026-09-26",
        "title": "Adrenalina IM y ácido tranexámico por kilo: comprensión, validación y ejecución separadas",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«TXA 15 mg/kg» se leía como 15 mg fijos y el rango lo rechazaba; «adrenalina 0,01 mg/kg IM» "
                   "caía al lector de infusiones. Ahora ambas se entienden por kilo, se convierten con el peso de "
                   "la ficha, se muestran como se escribieron y el rango juzga abiertamente la dosis resultante; "
                   "nada se corrige en silencio. Un TXA sin dosis aplica su carga fija estándar de 1 g y lo dice "
                   "en el registro, en vez de aplicarla calladamente."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["family_parser", "family_engine", "weight_based_doses"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_tranexamic_acid_per_kilogram_converts_and_a_missing_dose_is_stated",
                  "test_weight_and_height.py::test_intramuscular_epinephrine_per_kilogram_converts_and_is_judged_openly"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-16",
        "date": "2026-09-26",
        "title": "Función renal residual declarable; el caso en diálisis deja de orinar 70 mL/h",
        "scope": {"level": "variant", "family": "bradycardia", "variants": ["bradycardia_hyperk_63m"]},
        "kind": "clinical_decision_applied",
        "reason": ("Punto 4: un caso puede declarar su función renal basal (engine.renal): «minimal» para «I pass "
                   "almost no urine» -- oligúrico, nunca anuria absoluta, con una participación residual del 10% "
                   "como convención del simulador presentada como decisión pendiente (decisión D) -- o una basal "
                   "absoluta en mL/h cuando la facultad la fije. La misma participación limita la respuesta a la "
                   "furosemida. Nada cambia en bloque: sólo el caso que lo declara, y un encuentro guardado "
                   "conserva la copia de caso con la que se lanzó."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["urine_output", "clinical_cases"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_the_dialysis_case_no_longer_makes_the_urine_of_a_working_kidney",
                  "test_weight_and_height.py::test_an_encounter_saved_before_the_declaration_keeps_its_own_case_copy",
                  "test_weight_and_height.py::test_no_other_case_changed_its_urine_and_a_declared_absolute_baseline_is_possible"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-17",
        "date": "2026-09-26",
        "title": "El peso seco inferido (117 kg) se retira: no está registrado hasta que la facultad lo defina",
        "scope": {"level": "variant", "family": "bradycardia", "variants": ["bradycardia_hyperk_63m"]},
        "kind": "clinical_decision_applied",
        "reason": ("Punto 7: los 117 kg salían de restar 5 kg por dos sesiones perdidas -- una propuesta, no un "
                   "antecedente demostrado. En las versiones nuevas del caso el peso seco no está disponible; la "
                   "ficha no lo muestra y una dosis «de peso seco» pregunta por el dato faltante conservando la "
                   "orden completa. Lo ya mostrado en encuentros guardados queda intacto en su copia."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["patient_body", "tools_case_bodies"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_the_dry_weight_is_not_recorded_until_the_faculty_defines_it"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-18",
        "date": "2026-09-26",
        "title": "La evaluación conoce sus convenciones: alcance por observación en el Brief y junto a la rúbrica",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Punto 5: que la rúbrica no puntúe mg/kg no elimina los efectos indirectos (gases, presión, "
                   "duración del bloqueo, diuresis). model_conventions identifica por encuentro las observaciones "
                   "que dependen de una convención pendiente y las muestra, con su decisión, en el Faculty Brief y "
                   "junto a la sugerencia de rúbrica, con la regla de no fundar una deficiencia sólo en ellas. El "
                   "alcance es la observación, nunca el dominio, y la validación docente se mantiene."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["model_conventions", "faculty_report", "rubric_portal", "weight_based_doses"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_model_conventions.py::test_a_per_kilogram_dose_on_the_convention_is_named_with_its_decision",
                  "test_model_conventions.py::test_an_explicitly_named_weight_type_is_not_a_convention_note",
                  "test_model_conventions.py::test_a_patient_without_the_relevant_gap_carries_no_weight_note",
                  "test_model_conventions.py::test_the_dialysis_case_notes_its_residual_diuresis_only_when_urine_was_touched",
                  "test_model_conventions.py::test_the_rule_bounds_the_observation_and_not_the_domain"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-19",
        "date": "2026-09-26",
        "title": "Imágenes: los rangos de IMC orientan sin excluir por poco, y la nota de la foto es neutral",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Punto 6: una ficha a menos de 2 puntos de IMC del rango de una contextura es una diferencia "
                   "pequeña alrededor de un límite -- la foto sigue usable, ordenada tras cualquier ajuste mejor, y "
                   "nunca motiva pagar un reemplazo; sólo más allá la contradicción es clara. La sala muestra una "
                   "misma frase neutral junto a toda foto vigente, sin nombrar qué hallazgos no muestra (nombrarlos "
                   "revelaba qué define el caso); los códigos siguen en el registro de visualizaciones y en la "
                   "revisión docente. Se planifica la tanda 7 (V34 para pulmonary_edema_75f, el caso sin foto)."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["image_identities", "image_selection", "clinical_scene", "image_arrivals"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_image_identities.py::test_only_a_plain_contradiction_excludes_and_the_ranges_guide_the_choice",
                  "test_image_identities.py::test_photographed_people_are_matched_by_how_their_photograph_looks",
                  "test_the_room_shows_the_bank.py::test_the_room_s_still_view_note_is_neutral_and_the_record_keeps_the_codes"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-20",
        "date": "2026-09-26",
        "title": "La prueba que dependía del orden: el reemplazo del generador de una prueba no sobrevive a su fin",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Punto 3: test_problem_launch::test_new_ai_case_is_persisted_and_resumed_without_reauthoring fallaba "
                   "sólo después de test_cognitive_encounters en el mismo proceso. Reproducida: el fixture shared_app "
                   "reemplazaba sólo encounter_generator.generate_encounter, y curriculum_runtime, importado por primera "
                   "vez dentro de ese intervalo por la primera ejecución de la app, guardaba el reemplazo después de la "
                   "restauración; la prueba siguiente lanzaba un caso del banco en vez de uno generado. El estado "
                   "compartido estaba en la prueba, no en la aplicación, donde nada reemplaza el generador. El fixture "
                   "carga los dos alias antes de reemplazarlos y restaura ambos, como ya hacía test_curriculum_app; el "
                   "código de la aplicación no cambia."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["test_cognitive_encounters"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_cognitive_encounters.py::test_the_replay_fixture_leaves_no_generator_behind",
                  "test_problem_launch.py::test_new_ai_case_is_persisted_and_resumed_without_reauthoring"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-21",
        "date": "2026-09-26",
        "title": "Una dosis por kilo conserva la cantidad del residente con la unidad escrita como en el registro",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Al mostrar la dosis por kilo como se escribió (C-2026-09-26-15), la unidad quedaba tal cual en "
                   "minúsculas: «80 UI/kg» se registraba «80 ui/kg» junto a «3760 units». Se conservan la cantidad y la "
                   "unidad del residente (1 mcg/kg sigue en microgramos, no 0,001 mg/kg) con la grafía del registro: "
                   "UI, U y unidades son units; gramos es g. La dosis ejecutada no cambia y la etiqueta vuelve a la "
                   "que citan las pruebas de C-2026-09-27-03."),
        "authorised_by": INSTRUCTION_2026_09_26B,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_doses_by_solution_and_by_weight.py::test_a_dose_per_kilogram_keeps_the_resident_s_amount_in_the_record_s_units",
                  "test_doses_by_solution_and_by_weight.py::test_a_dose_per_kilogram_uses_the_weight_in_the_chart",
                  "test_weight_and_height.py::test_fentanyl_doses_are_read_written_and_bounded_in_micrograms"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-22",
        "date": "2026-09-26",
        "title": "Los documentos se escriben en el idioma en que se jugó el encuentro; quien los abre puede elegir el otro",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Un encuentro guarda el idioma de pantalla con que se cerró (encounter_language, fuera de toda "
                   "huella de análisis). El Management Trace, el Faculty Brief y el documento de rúbrica se escriben "
                   "en ese idioma, con un selector Español/English junto a cada descarga; el documento de rúbrica "
                   "dejó de salir siempre en inglés. Un encuentro cerrado antes no registró idioma y no se adivina: "
                   "sus documentos siguen la elección de quien los abre, como antes. Nada se regenera."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["language", "document_language", "curriculum_runtime", "app",
                                "management_trace_report", "faculty_report", "rubric_report",
                                "management_trace_portal", "resident_portal", "faculty_portal"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_document_language.py::test_an_encounter_that_recorded_no_language_at_its_start_records_the_one_it_closes_in",
                  "test_document_language.py::test_the_language_chosen_at_the_start_holds_through_the_encounter_and_its_documents",
                  "test_document_language.py::test_the_language_is_read_from_the_record_and_never_guessed",
                  "test_document_language.py::test_the_management_trace_is_written_in_the_language_it_is_given",
                  "test_document_language.py::test_the_faculty_brief_is_written_in_the_language_it_is_given",
                  "test_document_language.py::test_the_rubric_document_is_written_in_the_language_it_is_given",
                  "test_document_language.py::test_the_faculty_page_offers_the_encounter_s_language_first",
                  "test_document_language.py::test_the_faculty_brief_downloaded_is_in_the_chosen_language"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-23",
        "date": "2026-09-26",
        "title": "Un documento en español dice en español sus propias palabras",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("Lo que el documento arma alrededor de sus valores salía en inglés dentro de un documento en "
                   "español: encabezados de decisión, «Based on», signos observados y sus valores, «Changed / "
                   "Unchanged», nombres de exámenes y campos de resultado, órdenes (ingresos, interconsultas, "
                   "solicitudes, oxígeno), temas de historia, dominios, notas de convenciones y la trazabilidad "
                   "de la rúbrica. Ahora se escriben en español con el catálogo revisado (sin IA); dosis, unidades, "
                   "números y nombres de fármacos no cambian (decisión 16) y el camino en inglés queda idéntico. "
                   "Quedan fuera, en sus propias etapas: el texto del modelo, la narrativa del caso y los títulos "
                   "oficiales de los objetivos del currículo (redacción oficial, 2026-09-23)."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["management_trace_report", "faculty_report", "report_presentation",
                                "rubric_presentation", "model_conventions", "language", "history_topics",
                                "report_language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_document_language.py::test_a_spanish_document_says_its_own_words_in_spanish",
                  "test_document_language.py::test_an_order_is_written_in_spanish_with_its_dose_untouched",
                  "test_document_language.py::test_the_history_topics_have_spanish_names",
                  "test_the_documents_speak_the_readers_language.py::test_no_document_word_stays_english_when_the_reader_chose_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-24",
        "date": "2026-09-26",
        "title": "El texto del modelo se traduce al pedirlo, una vez, y el original en inglés sigue siendo el registro",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Decisión docente del 2026-09-26: el análisis de IA se sigue generando en inglés (la evaluación, "
                   "el registro de correcciones y la reproducibilidad leen ese original) y, al pedir un documento en "
                   "español, se traducen exactamente las frases del modelo que imprime, después de las correcciones "
                   "registradas. La traducción se guarda por el hash del inglés y del prompt (mrs_prose_translations) "
                   "y se reutiliza; una frase corregida se traduce de nuevo. Nunca se envían las palabras del "
                   "residente ni el texto propio del documento. Sin clave configurada (o sin conexión) no se traduce "
                   "nada y el documento lo dice. Modelo: MRS_TRANSLATION_MODEL (por defecto gpt-5-mini)."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["prose_translation", "management_trace_report", "faculty_report", "rubric_report",
                                "rubric_presentation", "management_trace_portal", "resident_portal",
                                "faculty_portal"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_prose_translation.py::test_a_translation_is_paid_for_once_and_reused",
                  "test_prose_translation.py::test_english_asks_for_nothing_and_no_key_translates_nothing",
                  "test_prose_translation.py::test_the_management_trace_sends_only_the_model_s_sentences",
                  "test_prose_translation.py::test_the_faculty_brief_sends_only_the_model_s_sentences",
                  "test_prose_translation.py::test_the_rubric_document_sends_the_proposal_s_prose_and_never_the_learner_s_words",
                  "test_prose_translation.py::test_a_document_without_translations_keeps_the_english_and_says_so"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-26-25",
        "date": "2026-09-26",
        "title": "La narrativa de los 31 casos del banco en español, usada sólo después de la revisión docente de cada caso",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Decisión docente del 2026-09-26: la presentación, quién da la historia, las respuestas de la "
                   "anamnesis, el examen físico y la prosa de los informes de exámenes de los 31 casos se traducen "
                   "como datos junto al inglés (case_text/es/, tools_case_text.py), y un caso se muestra en español "
                   "sólo después de que un docente aprueba su traducción en el panel docente. La revisión queda con "
                   "la cuenta de quien la registra y nombra la versión exacta leída; un cambio posterior en cualquiera "
                   "de los dos idiomas devuelve el caso a pendiente, y un pasaje cuyo inglés cambió no se usa. La "
                   "aprobación vale sólo para su caso: una frase que otro caso dice igual sigue en inglés en él. Un "
                   "pasaje se reemplaza entero o no se reemplaza, de modo que ninguna línea mezcla idiomas. El registro "
                   "del encuentro sigue en inglés; el español es presentación. La etiqueta fija que la sala pone "
                   "junto a la fuente de la historia se traduce con ella («Fuente de la historia: Esposa»). "
                   "Además, la orden de ECG derecho se presenta como «derivaciones derechas», igual que la "
                   "posterior."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["case_text", "case_text_portal", "tools_case_text", "language", "app",
                                "management_trace_report", "faculty_report", "rubric_report",
                                "curriculum_runtime"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_case_text.py::test_every_drafted_passage_translates_what_its_case_says_today",
                  "test_case_text.py::test_nothing_is_spanish_until_a_faculty_member_approves_it",
                  "test_case_text.py::test_an_approval_is_the_faculty_member_s_and_names_what_they_read",
                  "test_case_text.py::test_an_edit_after_the_approval_takes_the_case_back_to_pending",
                  "test_case_text.py::test_a_passage_whose_english_changed_is_not_used_even_in_an_approved_case",
                  "test_case_text.py::test_a_sentence_is_replaced_whole_or_not_at_all",
                  "test_case_text.py::test_the_room_reads_the_approved_narrative_of_its_own_case",
                  "test_case_text.py::test_the_room_s_arrival_line_is_whole_in_one_language",
                  "test_case_text.py::test_approvals_carried_from_another_deployment_count_for_the_same_words",
                  "test_case_text.py::test_the_documents_use_the_approved_narrative_in_spanish_only",
                  "test_case_text.py::test_the_review_page_records_the_approval_of_whoever_signs_it"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-01",
        "date": "2026-09-27",
        "title": "Peso y talla en los 31 casos del banco y en la ficha, sólo para encuentros nuevos",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Cada caso del banco registra peso y talla y cómo se obtuvieron (medido, referido o estimado); el "
                   "paciente en diálisis registra además su peso seco previo, rotulado como tal. La tabla sale de un "
                   "sorteo reproducible (tools_case_bodies.py) con las condiciones docentes: contextura independiente "
                   "de edad, diagnóstico y gravedad; sin peso normal por quimioterapia, alcohol o baja ingesta; tallas "
                   "variadas; sin mirar las fotos ni cambiar antecedentes. La ficha los muestra. Un encuentro nuevo "
                   "lleva weight_rules en su spec; uno lanzado antes no, y conserva sus datos y reglas."),
        "authorised_by": INSTRUCTION_2026_09_27,
        "affects": {"modules": ["patient_body", "clinical_cases", "cognitive_generator", "generated_case", "app",
                                "language", "tools_case_bodies"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_every_bank_case_records_its_weight_and_height_and_how_each_was_obtained",
                  "test_weight_and_height.py::test_the_table_is_the_seeded_draw_and_meets_the_faculty_s_conditions",
                  "test_weight_and_height.py::test_the_dry_weight_is_not_recorded_until_the_faculty_defines_it",
                  "test_weight_and_height.py::test_the_chart_says_when_a_weight_is_an_estimate",
                  "test_weight_and_height.py::test_new_encounters_carry_the_rules_and_old_ones_keep_theirs",
                  "test_hypoglycemia_preservation.py::test_bank_cases_match_the_record_except_declared_corrections"],
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "variant_fields": ["/patient/body"]},
    },
    {
        "id": "C-2026-09-27-02",
        "date": "2026-09-27",
        "title": "Volumen corriente por kilo sobre el peso corporal predicho; el volumen absoluto se respeta",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión B: un volumen corriente escrito en mL/kg se calcula sobre el peso predicho (Devine/ARDSNet, "
                   "por sexo y talla) y el registro muestra la fórmula; un tipo de peso nombrado por el residente se "
                   "respeta. Un volumen absoluto queda como se escribió: al pasar de mL/kg a mL en un ajuste, el valor "
                   "por kilo arrastrado sobrescribía el absoluto (defecto corregido). La ventilación minuto requerida y "
                   "el volumen por defecto no cambian: son decisiones pendientes."),
        "authorised_by": INSTRUCTION_2026_09_27,
        "affects": {"modules": ["asthma_ventilation", "family_engine", "active_order_context", "family_parser"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_weight_and_height.py::test_a_tidal_volume_per_kilogram_is_on_the_predicted_body_weight_with_its_formula",
                  "test_weight_and_height.py::test_an_absolute_tidal_volume_is_kept_as_written_even_after_one_per_kilogram",
                  "test_weight_and_height.py::test_a_weight_type_the_resident_names_for_the_tidal_volume_is_kept",
                  "test_weight_and_height.py::test_before_the_weight_rules_a_tidal_volume_per_kilogram_stays_on_70_kg",
                  "test_weight_and_height.py::test_the_undecided_physiology_keeps_the_weight_it_was_calibrated_on"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-03",
        "date": "2026-09-27",
        "title": "Dosis por kilo: el tipo de peso explícito se respeta, se registra el peso usado y un mismo efecto por dosis",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión F: el lector ya no pregunta el peso que está en la ficha; usa el tipo de peso que escribe "
                   "el residente, el que eligió antes para el mismo fármaco, una regla acordada o el peso real de la "
                   "ficha, y pregunta una vez por fármaco sólo si el peso real supera en 30% al ideal y no hay regla "
                   "acordada. Cada orden registra el peso usado, su tipo y su origen. El efecto se mide sobre un único "
                   "peso por paciente, así que la misma cantidad tiene el mismo efecto. Se corrigen: los mL/kg de "
                   "cristaloide, que se leían como mL, y los mg/kg/min de sedación, que se dividían dos veces."),
        "authorised_by": INSTRUCTION_2026_09_27,
        "affects": {"modules": ["weight_based_doses", "patient_body", "family_engine", "family_parser",
                                "pending_family_orders", "inotrope_support", "airway_pharmacology", "app"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        # La conducta de "preguntar una vez si real ≥ 1,30 × ideal" fue la de la
        # primera revisión del sello y quedó conservada para esos encuentros;
        # C-2026-09-26-11 la retira para los lanzamientos nuevos. Las pruebas
        # citadas cubren hoy ambas revisiones con sus nombres actuales.
        "tests": ["test_weight_and_height.py::test_an_encounter_of_the_first_revision_still_asks_as_it_did",
                  "test_weight_and_height.py::test_the_same_amount_of_blocker_has_the_same_effect_however_it_was_written",
                  "test_weight_and_height.py::test_a_rate_per_kilogram_is_converted_on_the_chart_weight_and_recorded",
                  "test_weight_and_height.py::test_a_fluid_per_kilogram_is_a_volume_on_the_weight_not_that_many_millilitres",
                  "test_weight_and_height.py::test_a_sedation_rate_per_kilogram_per_minute_is_read_as_such",
                  "test_doses_by_solution_and_by_weight.py::test_a_dose_per_kilogram_uses_the_weight_in_the_chart",
                  "test_doses_by_solution_and_by_weight.py::test_an_encounter_of_the_first_revision_still_asks_the_weight_type",
                  "test_doses_by_solution_and_by_weight.py::test_an_encounter_launched_before_the_weight_rules_still_asks_the_weight"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-04",
        "date": "2026-09-27",
        "title": "Imágenes: compatibilidad visual amplia; se retira la diferencia rígida de 15 kg",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("La foto no se usa para atribuir un peso. Una persona sirve a un caso salvo que el cuerpo que muestra "
                   "la foto (encuadre de pecho hacia arriba, en cama, bajo la frazada) contradiga claramente el peso y "
                   "la talla de la ficha; los rangos son amplios. Las personas ya fotografiadas se leen por cómo se ven "
                   "(lectura del agente, para revisión docente); entre dos que sirven, primero la de cuerpo más cercano, "
                   "después de lo ya guardado. La identidad se mantiene durante el encuentro."),
        "authorised_by": INSTRUCTION_2026_09_27,
        "affects": {"modules": ["image_identities", "image_selection", "image_scene"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_image_identities.py::test_the_rigid_15_kg_rule_is_retired",
                  "test_image_identities.py::test_photographed_people_are_matched_by_how_their_photograph_looks",
                  "test_image_identities.py::test_every_bank_case_has_a_compatible_person",
                  "test_image_identities.py::test_between_two_who_fit_the_nearer_body_comes_first"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-05",
        "date": "2026-09-27",
        "title": "El registro completo del encuentro (PDF y Markdown de la revisión) se escribe en el idioma del encuentro",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("El cuarto PDF, el registro original completo con su revisión de decisiones, comparación experta y "
                   "plan de adaptación, seguía sólo en inglés. Ahora se escribe en el idioma en que se jugó el encuentro, "
                   "con un selector para elegir el otro; el JSON sigue siendo el registro tal como se guardó. Las "
                   "palabras propias del documento salen del catálogo revisado; las preguntas de reflexión y el modelo "
                   "experto de los encuentros del currículo se componen de nuevo desde la misma evidencia, con las "
                   "palabras del residente citadas tal como las escribió; lo que un caso antiguo escribió en inglés se "
                   "muestra así y el documento lo dice. El inglés queda idéntico."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["app", "cognitive_review", "report_language", "language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_review_record_language.py::test_the_record_follows_its_encounter_s_language_unless_its_reader_chooses",
                  "test_review_record_language.py::test_a_spanish_record_says_its_own_words_in_spanish",
                  "test_review_record_language.py::test_the_resident_s_words_stay_as_written_and_are_quoted_when_cited",
                  "test_review_record_language.py::test_the_expert_model_is_composed_again_from_the_same_evidence",
                  "test_review_record_language.py::test_a_prompt_written_in_english_for_its_case_is_shown_as_written_and_said_so",
                  "test_review_record_language.py::test_every_word_the_record_writes_can_be_said_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-06",
        "date": "2026-09-27",
        "title": "Un informe de examen dice su propia estructura en español, y una imagen se realiza, no se toma como muestra",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("En la sala y en los documentos en español, la estructura de los informes seguía en inglés: las "
                   "secciones y etiquetas del POCUS («HEART», «LV contractility:») y campos de laboratorio como «WBC "
                   "(K/µL)». Con los hallazgos de un caso aprobado en español (case_text), cada línea del POCUS habría "
                   "mezclado los dos idiomas. Las etiquetas se traducen donde el informe las escribe, nunca dentro de "
                   "los hallazgos. Además, la ecografía renal, el eFAST y la radiografía de pelvis decían «Sample "
                   "obtained at minute» («Muestra tomada»), como si fueran una muestra: ahora dicen «Performed» "
                   "(«Realizado»), igual que las demás imágenes. Sólo cambia el texto de encuentros nuevos."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["language", "family_reports"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_study_reports_in_spanish.py::test_every_study_name_and_field_label_has_its_spanish",
                  "test_study_reports_in_spanish.py::test_a_pocus_report_has_no_english_structure",
                  "test_study_reports_in_spanish.py::test_imaging_is_performed_and_only_a_specimen_is_sampled_in_both_languages",
                  "test_study_reports_in_spanish.py::test_an_approved_case_reads_its_reports_wholly_in_spanish",
                  "test_family_report_wording.py::test_only_a_specimen_is_a_sample"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-07",
        "date": "2026-09-27",
        "title": "La sala y las pantallas de revisión dicen en español, enteras, las frases fijas del motor",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("El ensayo de los 20 escenarios mostró en la sala en español líneas mezcladas: etiquetas de órdenes "
                   "del motor traducidas a medias («suero fisiológico 1000 mL IV started as a bolus…», «Epinephrine "
                   "inicio at 0.1 mcg/kg/min», «Tras requesting admission to ICU»), hallazgos de examen compuestos "
                   "por el motor («Respiratory rate: 34/min. Work of breathing: …»), el completado guiado del "
                   "razonamiento, los mensajes de órdenes no modeladas y otros avisos. Ahora cada frase fija se dice "
                   "entera desde el catálogo revisado; lo que escribió el residente se cita «así»; nombres de "
                   "fármacos, dosis y unidades como los escribe el motor (decisión 16). Las pantallas de revisión "
                   "(revisión de decisiones, comparación experta, plan de adaptación, resumen final) muestran sus "
                   "textos, preguntas y el modelo experto en el idioma de quien lee. El registro del encuentro nombra "
                   "ahora el caso de autor, que el estado congelado no guardaba, para usar su narrativa aprobada."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["language", "app", "report_language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_room_labels_in_spanish.py::test_an_engine_order_is_said_whole_in_spanish",
                  "test_room_labels_in_spanish.py::test_what_the_engine_writes_stays_as_written",
                  "test_room_labels_in_spanish.py::test_the_room_s_other_fixed_sentences_are_said_whole",
                  "test_room_labels_in_spanish.py::test_what_the_resident_wrote_is_quoted_not_translated",
                  "test_room_labels_in_spanish.py::test_an_examination_finding_the_engine_composes_is_said_whole",
                  "test_room_labels_in_spanish.py::test_the_neurological_finding_quotes_the_case_s_approved_words_only",
                  "test_room_labels_in_spanish.py::test_a_fixed_message_among_the_history_answers_is_said_whole",
                  "test_review_record_language.py::test_every_word_the_record_writes_can_be_said_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-08",
        "date": "2026-09-27",
        "title": "El portal del residente, la pantalla de la Management Trace y el registro de la sala en el idioma de quien lee",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Lo que el residente ve de sus encuentros guardados —su portal, su Management Trace en pantalla, el "
                   "registro decisión por decisión y la página del encuentro completado— dice sus propias palabras desde el "
                   "catálogo revisado (screen_language), en el idioma elegido. El razonamiento de la IA se muestra "
                   "traducido sólo si su traducción ya estaba guardada (la pantalla nunca paga una llamada); si no, en "
                   "inglés, y la pantalla lo dice. El nombre del caso sigue la narrativa aprobada. Una guarda recorre los "
                   "textos de estas pantallas y exige su español en el catálogo."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["screen_language", "resident_portal", "management_trace_portal", "app", "report_language"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_screens_speak_the_readers_language.py::test_every_word_the_screen_writes_can_be_said_in_spanish",
                  "test_screens_speak_the_readers_language.py::test_english_is_returned_untouched"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-09",
        "date": "2026-09-27",
        "title": "Los portales docentes, la rúbrica, el progreso, el banco de imágenes, las cuentas y el currículo en el idioma de quien lee",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Las pantallas del docente y del administrador —informe docente, rúbrica, progreso por objetivo, banco de "
                   "imágenes, cuentas y el panel del currículo— dicen sus propias palabras desde el catálogo revisado, con los "
                   "encabezados de sus tablas y las opciones de sus formularios. Lo guardado se muestra como se guardó: los "
                   "valores que se registran siguen en inglés y sólo cambia cómo se leen. El aviso que decía que la información "
                   "del paciente está en inglés dice ahora que sigue el idioma de la barra lateral. La guarda recorre también "
                   "estos portales y exige cada frase pedida al catálogo tal como se escribe, con sus valores."),
        "authorised_by": INSTRUCTION_2026_09_26C,
        "affects": {"modules": ["screen_language", "faculty_portal", "rubric_portal", "progress_portal", "image_bank_portal",
                                "account_portal", "curriculum_runtime", "report_language"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_screens_speak_the_readers_language.py::test_every_word_the_screen_writes_can_be_said_in_spanish",
                  "test_screens_speak_the_readers_language.py::test_every_wrapped_phrase_is_in_the_catalog_as_written"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-10",
        "date": "2026-09-27",
        "title": "Los descriptores de la rúbrica en español, sólo después de la aprobación docente de cada dominio",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Lo que evalúa cada dominio y sus cuatro descriptores de nivel son los criterios de la rúbrica. Su "
                   "español es un borrador junto al inglés (rubric_text/es/descriptors.json) que un docente revisa dominio "
                   "por dominio en el panel docente, como la narrativa de los casos. Un dominio se lee en español sólo "
                   "cuando está aprobado y cada descriptor sigue traduciendo el inglés vigente; si no, en inglés, completo. "
                   "La aprobación queda con la cuenta de quien aprueba y nombra el texto exacto que leyó. Los criterios no "
                   "cambian: los puntajes, la propuesta de la IA y su prompt siguen usando el inglés. Nada se aprobó."),
        "authorised_by": INSTRUCTION_2026_09_27B,
        "affects": {"modules": ["rubric_text", "rubric_text_portal", "rubric_portal", "curriculum_runtime",
                                "report_language"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_rubric_text.py::test_nothing_is_spanish_until_a_faculty_member_approves_it",
                  "test_rubric_text.py::test_the_criteria_the_scores_and_the_ai_use_stay_english_whatever_is_approved"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-11",
        "date": "2026-09-27",
        "title": "Revisión docente de la traducción de la rúbrica: redacción, orientación frente a indicación, ayuda y autonomía, D4 frente a D5",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Seis descriptores reescritos como pidió el docente (D1 niveles 1 y 3, D3 nivel 2, D4 nivel 3, D5 "
                   "nivel 3); siguen sin aprobar y los corregidos necesitan una aprobación nueva. «Indicación» queda para "
                   "las órdenes clínicas y «orientación» para la ayuda al residente: la autonomía «Con indicaciones» pasa a "
                   "«Con orientación» y las «indicaciones de decisión» del informe docente a «preguntas por decisión». Los "
                   "formularios donde se declara la ayuda y se registra la autonomía dicen, en inglés y en español, qué "
                   "cuenta como ayuda; la escala, el prompt del informe docente y la procedencia no cambian. La pantalla de "
                   "la rúbrica explica D4 frente a D5, y el panel de revisión dice que aprobar la traducción no valida el "
                   "instrumento ni demuestra equivalencia entre idiomas."),
        "authorised_by": INSTRUCTION_2026_09_27C,
        "affects": {"modules": ["rubric_text", "rubric_text_portal", "rubric_portal", "encounter_context",
                                "faculty_portal", "progress_portal", "report_language"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_rubric_text.py::test_the_faculty_review_of_2026_09_27_is_applied_word_for_word",
                  "test_rubric_text.py::test_indicacion_is_kept_for_clinical_orders_and_orientacion_is_the_help_a_resident_receives",
                  "test_autonomy_guidance.py::test_a_faculty_member_reads_it_where_help_is_declared_and_where_autonomy_is_recorded"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-12",
        "date": "2026-09-27",
        "title": "El idioma del encuentro se fija al iniciarlo y el selector queda bloqueado mientras está en curso",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("El encuentro guarda como encounter_language el idioma de pantalla con que se inicia, y el selector "
                   "de idioma queda bloqueado hasta que se cierra; antes y después es la preferencia de quien mira. Ese "
                   "idioma sigue siendo el de partida de todos sus documentos, que pueden pedirse en el otro, y las "
                   "pantallas del docente siguen su propio idioma. Un encuentro que no registró idioma al iniciarse "
                   "conserva la regla anterior (el idioma con que se cierra) y los históricos siguen la elección de quien "
                   "lee: nada se migra. Análisis, puntajes y documentos ya generados no cambian."),
        "authorised_by": INSTRUCTION_2026_09_27D,
        "affects": {"modules": ["app", "curriculum_runtime", "document_language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_document_language.py::test_the_language_chosen_at_the_start_holds_through_the_encounter_and_its_documents",
                  "test_document_language.py::test_a_faculty_member_reads_in_their_own_language_and_the_documents_start_in_the_encounter_s",
                  "test_document_language.py::test_closing_keeps_the_language_the_encounter_started_in"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-27-13",
        "date": "2026-09-27",
        "title": "DF-7: el razonamiento del residente se registra como lo escribió en el Management Trace",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Registrado en el ciclo 8 (TD-06): el registro no nombraba esta corrección del ciclo 2 (commit "
                   "f1948f1). El modelo de trabajo, la prioridad, el efecto esperado y el motivo de una orden se "
                   "leían mal por clase: «IM» reescrito como «I am», un conector cortado dentro de una palabra, la "
                   "orden arrastrada dentro del modelo y la razón que no llegaba a ser la justificación. Se corrigió "
                   "por clase, en inglés y en español, sin cambiar lo que se ejecuta. Medición en "
                   "docs/MEDICION_RECONOCIMIENTO_ORDENES.md, ciclo 2."),
        "authorised_by": ("Instrucción docente del 2026-09-27, ciclo 2 del AI Advisor (DF-7: fidelidad del "
                          "razonamiento en el Management Trace)"),
        "affects": {"modules": ["app", "family_parser", "tools_order_reading"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_reasoning_fidelity_classes.py::test_the_intramuscular_route_is_never_rewritten_as_i_am",
                  "test_reasoning_fidelity_classes.py::test_a_model_stops_before_the_order_that_follows_it",
                  "test_reasoning_fidelity_classes.py::"
                  "test_the_reason_given_for_an_order_is_its_rationale_in_both_languages",
                  "test_reasoning_fidelity_classes.py::"
                  "test_the_same_finding_makes_a_working_model_in_both_languages"],
    },
    {
        "id": "C-2026-09-27-14",
        "date": "2026-09-27",
        "title": "DF-10: el alta conserva el plan con el que se escribe, en ambos idiomas",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Registrado en el ciclo 8 (TD-06): el registro no nombraba esta corrección del ciclo 3 (commits "
                   "9d35b00 y e54b919). «Discharge him with orthopedic follow-up» y «lo doy de alta con control en "
                   "policlínico» ejecutaban el alta y perdían el seguimiento, que sí se guardaba escrito después "
                   "del alta. Ahora el plan unido con with/con se registra como indicación al paciente, en el orden "
                   "escrito, y el alta sigue corriendo. «OK to discharge…» quedó como KD-05 y se corrige en el "
                   "ciclo 8 (C-2026-09-28-23)."),
        "authorised_by": ("Instrucción docente del 2026-09-27, ciclo 3 del AI Advisor (DF-10: el seguimiento unido "
                          "al alta con with/con)"),
        "affects": {"modules": ["family_parser", "unexecuted_items", "language", "app"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_a_discharge_keeps_the_plan_it_is_written_with.py::"
                  "test_the_follow_up_written_into_the_discharge_is_kept_and_the_discharge_still_runs",
                  "test_a_discharge_keeps_the_plan_it_is_written_with.py::"
                  "test_the_follow_up_and_the_return_advice_keep_the_order_they_were_written_in",
                  "test_a_discharge_keeps_the_plan_it_is_written_with.py::test_an_admission_written_with_a_plan_is_left_as_it_was"],
    },
    {
        "id": "C-2026-09-28-01",
        "date": "2026-09-28",
        "title": "C14 declarado caso por caso en el banco: 14 con oportunidad, 16 sin ella y acs_54m_inferior sin revisar",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Las decisiones A–H sobre C14 (usar el POCUS para guiar el manejo) se escriben en el bloque objectives "
                   "de 30 casos del banco (case_assessment_bank.C14_DECLARATIONS), cada una con quién la revisó, cuándo, "
                   "su grupo de decisión y la versión C14-REVIEW-1; un NO lleva su razón. acs_54m_inferior queda sin "
                   "declarar hasta resolver la contradicción entre el compromiso del ventrículo derecho y su POCUS. Una "
                   "oportunidad sólo hace evaluable C14 en un encuentro nuevo y nunca lo observa: la observación sigue "
                   "siendo la del docente. Un NO no es evaluable, nunca una falla. La regla transitoria se retira sólo "
                   "para C14 y sólo en los casos revisados; TD1, F1, C1, C3 y C4 la conservan. Los encuentros ya "
                   "iniciados conservan su base congelada. Dominios, eventos críticos y puntajes no cambian."),
        "authorised_by": INSTRUCTION_2026_09_28,
        "affects": {"modules": ["case_assessment_bank", "c14_review"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_c14_opportunities.py::test_the_bank_holds_a_reviewed_row_for_every_case",
                  "test_c14_opportunities.py::test_a_no_encounter_cannot_confirm_c14_and_records_no_failure",
                  "test_c14_opportunities.py::test_historical_observations_are_neither_reanalysed_nor_lost",
                  "test_c14_review.py::test_the_bank_carries_exactly_what_the_approved_answers_and_the_later_decision_derive",
                  "test_evaluation_basis.py::test_the_legacy_snapshot_is_the_code_before_the_change_for_every_other_case",
                  "test_hypoglycemia_preservation.py::test_declarations_match_the_record_except_the_new_version"],
        # The three hypoglycaemia cases now carry their C14 row: a new version of their declaration.
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "declaration": "new_version"},
    },
    {
        "id": "C-2026-09-28-02",
        "date": "2026-09-28",
        "title": "KD-01: una vía escrita antes del fármaco, sin verbo, es la vía de ese fármaco",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«IV morphine 4 mg», «Oral paracetamol 1 g» o «Nebulized albuterol 2.5 mg» se devolvían como órdenes "
                   "no reconocidas y retenían el resto del envío. Corregido por clase: una palabra de vía que el lector ya "
                   "lee (shared_order_language.ROUTE_BEFORE_THE_DRUG, ninguna vía nueva), seguida de un fármaco que "
                   "conoce y su dosis, se salta para encontrar la orden y se lee donde fue escrita; la orden es la misma "
                   "que escrita con el fármaco primero. En una lista esa vía es sólo de su fármaco: «Aspirin 300 mg, IV "
                   "morphine 4 mg» ya no da la aspirina IV (la misma confusión). Un «in» suelto no se salta (KB-02); un "
                   "fluido nombrado en palabras queda como KD-15. Presente en el baseline español del piloto; corregido "
                   "desde el baseline inglés de validación."),
        "authorised_by": INSTRUCTION_2026_09_28,
        "affects": {"modules": ["family_parser", "shared_order_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_a_route_written_before_the_drug.py::test_the_route_before_the_drug_is_read_as_that_drug_s_route",
                  "test_a_route_written_before_the_drug.py::test_it_is_the_same_order_as_the_drug_written_first",
                  "test_a_route_written_before_the_drug.py::test_the_route_before_a_drug_reaches_no_other_order",
                  "test_a_route_written_before_the_drug.py::test_input_execution_and_trace_through_the_real_page"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-03",
        "date": "2026-09-28",
        "title": "Un encuentro nuevo empieza sin el cierre del encuentro anterior",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Auditoría nocturna del ciclo 5 (59Z, aislamiento entre encuentros). Volver al panel reiniciaba el "
                   "encuentro pero no cómo había terminado el anterior: un aviso de cierre abierto («How is this "
                   "encounter ending?») abría el encuentro siguiente en el minuto 0 ofreciendo «Finish now», y el "
                   "registro de cierre anterior («clinical_close», minuto 2) se guardaba en el encuentro siguiente y "
                   "quedaba en él si se abandonaba, donde lo leen el brief docente y el tamizaje de la rúbrica. Ahora "
                   "reset_session() los quita, como ya quitaba el idioma del encuentro. Un encuentro retomado conserva "
                   "su propio aviso y uno cerrado su propio registro. Los registros ya guardados no se reescriben."),
        "authorised_by": INSTRUCTION_2026_09_28_NIGHT,
        "affects": {"modules": ["app"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_a_new_encounter_starts_without_the_last_close.py::"
                  "test_a_close_warning_left_open_does_not_open_the_next_encounter",
                  "test_a_new_encounter_starts_without_the_last_close.py::"
                  "test_the_last_close_record_is_not_the_next_encounter_s",
                  "test_a_new_encounter_starts_without_the_last_close.py::"
                  "test_a_resumed_encounter_keeps_its_own_close_warning"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-04",
        "date": "2026-09-28",
        "title": "DF-22: nueve clases de oración que perdían, invertían o retenían una orden de primera línea",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Auditoría del Trace del ciclo 5 (C01–C09), corregida por clase y no por frase: «X, si no responde, "
                   "Y» da X ahora y deja Y como plan (también con una condición entre la orden y su repetición); "
                   "«Diagnóstico: orden» ejecuta lo que sigue a los dos puntos salvo tras una condición, un tiempo, "
                   "una alternativa o algo pendiente, que se leen como antes; «Ahora X y luego repetir» da X y deja "
                   "la repetición como su plan; «Suspende A y cambia a B» suspende A e inicia B, y las formas de "
                   "suspender un cristaloide (hold, D/C, cierra, corta) ya no se pierden; el destino con «con/on» "
                   "tratamiento hace ambos y una receta del alta queda como receta; «Activo hemodinamia» activa; «Por "
                   "<razón> instalo…» ejecuta; el ácido tranexámico con su duración ya no retiene el paquete urgente; "
                   "un hallazgo tras la orden no es otra orden. Medido con frases de desarrollo y con tres conjuntos "
                   "ciegos internos. Lo que esos conjuntos hallaron en las correcciones mismas se corrigió después "
                   "de medir: el ácido tranexámico en la historia, en un pensamiento o en una retención; lo unido "
                   "con «y/and» a lo que hizo el equipo prehospitalario se pregunta y no se ejecuta; un rótulo con un "
                   "umbral, un estado a alcanzar o un resultado («Con angioTAC positivo:») es una condición; y la vía "
                   "por la que pasa un suero («SF 500 mL por VVP», «via the PIV») es su vía, no una vía nueva que "
                   "perdía el bolo. Los defectos que quedan están en KNOWN_DEFECTS y en el registro de deuda técnica. "
                   "Presente en el baseline español del piloto, que no se toca."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["family_parser", "family_engine", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_critical_clinical_language_regressions.py::test_the_reader_reads_the_order_that_runs_now",
                  "test_critical_clinical_language_regressions.py::test_a_near_miss_runs_nothing_it_should_not",
                  "test_critical_clinical_language_regressions.py::test_the_engine_runs_it",
                  "test_critical_clinical_language_regressions.py::"
                  "test_the_question_about_a_clause_joined_to_the_prehospital_account_reads_in_spanish",
                  "test_critical_clinical_language_regressions.py::test_the_stored_management_trace_records_what_was_written"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-05",
        "date": "2026-09-28",
        "title": "Lo que la página dice de una orden sigue a lo que el motor ejecutó; una aclaración no pierde la orden retenida",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("59O-03: la página anunciaba «Urgent intervention executed…» y ofrecía explicarla después antes de "
                   "ejecutar nada, aunque el motor rechazara el paquete; ahora el aviso y la oferta salen sólo de una "
                   "ejecución real, también cuando la respuesta a una aclaración la completa, y el análisis docente "
                   "marca «urgent_unheld» sólo si corrió. El aviso de la anulación docente dice si la orden no corrió. "
                   "Seguridad de la aclaración: «no sé» o «I don't know» ante una orden retenida la dejaba "
                   "desaparecer en español; ahora la mantiene y repite la pregunta, y una orden nueva que reemplaza a "
                   "la retenida lo dice. La traducción de esos avisos ya no queda a medias."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["app", "urgent_interventions", "faculty_analysis", "language"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_what_the_page_says_follows_what_ran.py::test_a_an_urgent_order_that_runs_is_announced_and_offered_for_explanation",
                  "test_what_the_page_says_follows_what_ran.py::test_c_an_unreadable_item_is_named_and_the_urgent_order_runs",
                  "test_what_the_page_says_follows_what_ran.py::test_d_f_e_a_question_holds_only_the_order_it_is_about",
                  "test_what_the_page_says_follows_what_ran.py::test_only_an_urgent_entry_that_ran_awaits_an_explanation"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-06",
        "date": "2026-09-28",
        "title": "L-F01: un encuentro antiguo se lee con los temas de historia de su propio caso",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Los temas de historia que un caso ofrecía se leían del banco vivo: un cambio del banco cambiaba el "
                   "«disponible y no preguntado» de encuentros antiguos y el tamizaje de eventos críticos que depende de "
                   "una pregunta. Ahora se leen del caso congelado con el encuentro (columna del encuentro, estado de la "
                   "sesión, o los nombres de los temas que lleva el payload de análisis, nunca el caso). Un encuentro "
                   "sin copia es legacy: sus temas quedan «no disponibles» y no se toman del banco de hoy. Las huellas "
                   "de los análisis guardados no cambian."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["history_review", "management_trace_store"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_an_old_encounter_keeps_its_own_history.py::test_version_a_stays_a_after_the_bank_changes_to_b",
                  "test_an_old_encounter_keeps_its_own_history.py::test_the_critical_event_screening_keeps_the_question_that_was_asked",
                  "test_an_old_encounter_keeps_its_own_history.py::test_a_legacy_encounter_without_its_case_is_unavailable_not_today_s_bank",
                  "test_an_old_encounter_keeps_its_own_history.py::test_carrying_the_topic_names_changes_no_saved_analysis_fingerprint"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-07",
        "date": "2026-09-28",
        "title": "L-F04: la trayectoria del perfil sigue a los encuentros, no a las confirmaciones",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("El perfil ordenaba las rúbricas confirmadas por la hora de confirmación: confirmar tarde un encuentro "
                   "anterior lo volvía el «último» y un residente que pasó de 1 a 3 veía «−2». Ahora se ordena por la "
                   "hora del encuentro y la hora de confirmación queda como metadato. Los promedios no dependen del "
                   "orden y no cambian; qué revisión de un encuentro cuenta (L-F02) no se toca."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["rubric_store", "rubric_progress"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_the_profile_follows_the_encounters.py::test_confirming_an_earlier_encounter_later_does_not_make_it_the_latest",
                  "test_the_profile_follows_the_encounters.py::test_the_means_are_the_same_whatever_the_order_of_confirmation"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-08",
        "date": "2026-09-28",
        "title": "DF-23: la acinesia de de Winter se sostiene con la arteria cerrada; bradycardia_bb_54f llega somnolienta",
        "scope": {"level": "variant", "family": "acs", "variants": ["acs_52m_de_winter", "bradycardia_bb_54f"]},
        "kind": "clinical_decision_applied",
        "reason": ("Las dos únicas correcciones de la auditoría DF-23 que cumplen las seis condiciones. De Winter llega "
                   "con «Akinesis of the anterior wall and apex» y el modelo, que parte toda oclusión en «mildly "
                   "reduced», tomaba el POCUS repetido con la arteria cerrada: una reperfusión espontánea que no "
                   "ocurrió. El caso declara su grado de llegada y su texto se mantiene hasta que el modelo lo alcanza "
                   "o se abre la arteria; la fisiología no cambia y los demás casos tampoco. bradycardia_bb_54f dice "
                   "cuatro veces que llega somnolienta y su estado de llegada quedaba en «Alert»: ahora llega "
                   "somnolienta y ya no «empeora» sola a los 5 minutos. Los encuentros guardados conservan su caso "
                   "congelado y sus informes."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["acs_reperfusion", "family_engine", "clinical_cases"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_the_case_says_what_the_patient_shows.py::test_the_de_winter_akinesis_stands_while_the_artery_is_closed",
                  "test_the_case_says_what_the_patient_shows.py::test_nothing_else_changes_in_de_winter_nor_in_the_other_occlusions",
                  "test_the_case_says_what_the_patient_shows.py::test_the_beta_blocker_overdose_arrives_drowsy_and_does_not_worsen_on_its_own"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-09",
        "date": "2026-09-28",
        "title": "Regresiones de las correcciones del ciclo 6 halladas por la revisión adversarial del diff, corregidas",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Una revisión adversarial del diff y una comparación con el lector del ciclo 5 sobre todos los "
                   "textos que tenemos hallaron lo que los conjuntos ciegos no vieron. «Hold NS, O2 4 L NC» quitaba "
                   "el oxígeno: el «stop» de C04 se prestaba a la orden siguiente (ahora no a una con su dosis, "
                   "volumen o flujo, ni a lo dicho del paciente; «suspender SF, O2 4 L NC» ya lo hacía antes); "
                   "«para los fluidos: Ringer…» se leía como suspender. La primera persona de C07 ejecutaba una "
                   "pregunta, una duda o un hábito («Should I give aspirin?», «por lo general administro…») y "
                   "retenía la adrenalina ante prosa («we give it 5 minutes»). La prueba de historia de C08 "
                   "silenciaba o retenía órdenes comunes («paracetamol… ya que AINE contraindicado», «epinephrine "
                   "given anaphylaxis», «urgent TXA 1 g IV»). El relato prehospitalario retenía órdenes del "
                   "residente y se saltaba con «, y». Además: una sedación con su procedimiento perdía la "
                   "sedación; un «RR 10» tras intubar se perdía; «with a norepinephrine infusion ready» la "
                   "iniciaba; un plan condicional con TXA se perdía; «si no, X» repetido tardaba minutos y un "
                   "rótulo con espacios, más; suspender un suero con duración tiraba la página; un caso autorado "
                   "que eligió el modelo perdía sus temas de historia; «no se administra…» se tomaba por «no sé». Y "
                   "uno anterior al ciclo: la activación de un servicio se prestaba a los fármacos que la seguían "
                   "(«activate the cath lab, aspirin 325 mg and ticagrelor 180 mg PO» los volvía interconsultas)."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE6,
        "affects": {"modules": ["family_parser", "family_engine", "pending_family_orders", "app", "history_review",
                                "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_critical_clinical_language_regressions.py::"
                  "test_what_the_adversarial_review_found_reads_as_cycle_5_did_or_better",
                  "test_critical_clinical_language_regressions.py::test_a_conditional_plan_that_names_tranexamic_acid_is_kept",
                  "test_critical_clinical_language_regressions.py::test_a_chain_of_conditions_and_a_run_of_spaces_are_read_in_time",
                  "test_critical_clinical_language_regressions.py::test_an_answer_in_the_first_person_is_not_taken_for_a_new_order",
                  "test_critical_clinical_language_regressions.py::test_a_stop_written_with_a_duration_does_not_break_the_page",
                  "test_critical_clinical_language_regressions.py::"
                  "test_the_first_line_orders_the_review_found_held_run_in_the_engine",
                  "test_an_old_encounter_keeps_its_own_history.py::test_an_authored_case_the_model_chose_keeps_its_frozen_topics",
                  "test_what_the_page_says_follows_what_ran.py::"
                  "test_only_a_reply_that_says_nothing_but_unsure_keeps_the_order_held"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-10",
        "date": "2026-09-28",
        "title": "C4 = NO en todo el entorno de observación: los 31 casos, los casos generados y PS001",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("TDFC-7 (y TDFC-8 para la analgesia del cólico): el motor no modela los componentes de la "
                   "sedación y analgesia procedural que observa C4, y pedir un procedimiento no es una oportunidad. "
                   "La razón es del entorno, no de los casos (H4 del ciclo 7). Cada caso del banco declara C4 NO con su "
                   "razón y su procedencia (case_assessment_bank.C4_DECLARATIONS), y el entorno declara lo mismo una vez "
                   "(observation_opportunities.ENVIRONMENT): evaluation_basis.freeze lo congela en todo encuentro nuevo, "
                   "también en los generados y en los que no tienen caso autorado. Es prospectivo: un encuentro congelado "
                   "antes conserva la transición con que empezó, y una observación ya confirmada no se pierde ni se relee. "
                   "El motor no se tocó; la evidencia C4 vendrá de simulación procedural u observación en el lugar de "
                   "trabajo."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["case_assessment_bank", "observation_opportunities", "evaluation_basis",
                                "progress_store"],
                    "versions": {"opportunities": {"from": "1.0", "to": "1.1"}}},
        "clinical_relevance": "clinical",
        "tests": ["test_c4_is_not_observable_in_this_environment.py::"
                  "test_every_bank_case_declares_c4_no_with_its_reason_and_provenance",
                  "test_c4_is_not_observable_in_this_environment.py::"
                  "test_encounters_outside_the_bank_are_frozen_with_the_environment_s_no",
                  "test_c4_is_not_observable_in_this_environment.py::"
                  "test_an_encounter_frozen_before_the_environment_keeps_the_transition",
                  "test_c4_is_not_observable_in_this_environment.py::"
                  "test_a_c4_observation_confirmed_before_stays_and_is_not_re_read",
                  "test_c4_is_not_observable_in_this_environment.py::test_the_faculty_cannot_confirm_c4_in_a_new_encounter"],
        # The three hypoglycaemia cases now carry their C4 row: a new version of their declaration.
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "declaration": "new_version"},
    },
    {
        "id": "C-2026-09-28-11",
        "date": "2026-09-28",
        "title": "C14 NO en acs_54m_inferior: los 31 casos del banco quedan revisados para C14",
        "scope": {"level": "variant", "variants": ["acs_54m_inferior"]},
        "kind": "clinical_decision_applied",
        "reason": ("DF-20 no cambió los datos ni la fisiología del caso, y el docente confirmó su C14 NO (H3 del ciclo "
                   "7) con una razón sobre la oportunidad de observación y no sobre lo que el POCUS puede mostrar: "
                   "reconocer el compromiso del ventrículo derecho con el POCUS disponible no es una expectativa que "
                   "establezca el marco ACEP 2016 usado aquí, y los nitratos, la antiagregación y el volumen prudente "
                   "dependen sobre todo del ECG, de las derivadas derechas y de la hemodinamia. La fila lleva la "
                   "revisión C14-REVIEW-2; c14_review.LATER la aplica después de las respuestas A–H, que no cambian. "
                   "Los encuentros ya iniciados conservan su base congelada."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["case_assessment_bank", "c14_review"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_c14_opportunities.py::test_acs_54m_inferior_is_no_for_the_opportunity_not_for_what_pocus_can_show",
                  "test_c14_opportunities.py::test_the_bank_holds_a_reviewed_row_for_every_case",
                  "test_c14_review.py::test_the_later_decision_settles_only_the_row_decision_a_left_open"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-12",
        "date": "2026-09-28",
        "title": "TD-21: transfundir una hemorragia activa en trauma ya no dispara una sobrecarga falsa",
        "scope": {"level": "family", "family": "trauma"},
        "kind": "clinical_decision_applied",
        "reason": ("Principio D aprobado por el docente: mientras la hemorragia modelada siga activa (una fuente que "
                   "sangra o sangre perdida no repuesta), una hemoglobina ≥ 10 aislada no es evidencia de sobrecarga, "
                   "porque la familia trauma no baja la hemoglobina con la pérdida. Las unidades dadas entonces no se "
                   "cuentan como innecesarias; con el sangrado controlado y la pérdida repuesta, la regla vuelve. Sin "
                   "equivalencia mL-unidades ni umbral nuevo. La HDA, cuya hemoglobina sí sigue la pérdida, no cambia "
                   "(regla del 2026-09-20). Un solo interruptor la revierte. Sin cambios en el −3, los eventos críticos "
                   "ni las rúbricas. Detalle y ANTES/DESPUÉS en docs/TD21_SOBRECARGA_TRANSFUSIONAL.md."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["family_engine", "trauma_hemorrhage"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_transfusion_overload.py::"
                  "test_an_appropriate_transfusion_during_an_active_haemorrhage_is_not_an_overload",
                  "test_transfusion_overload.py::"
                  "test_once_the_bleeding_is_controlled_and_the_loss_replaced_more_blood_overloads_again",
                  "test_transfusion_overload.py::test_the_haemoglobin_still_decides_where_it_follows_the_loss",
                  "test_transfusion_overload.py::test_the_suspension_is_one_switch_that_goes_back_to_the_haemoglobin_alone"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-13",
        "date": "2026-09-28",
        "title": "TD-26: cada hemoderivado se lee como se escribió; ninguno se pierde en silencio ni se vuelve otro",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente TD-26 (ciclo 7, estándar A–J). Los glóbulos rojos corren en las unidades escritas "
                   "(1 a 4 por orden, la regla del motor), también como los escribe la ficha: «2 U GR O negativo», "
                   "«O-neg», «packed cells», «no cruzados». El plasma, las plaquetas, el crioprecipitado y la sangre "
                   "total se registran como indicados, con su efecto fisiológico no modelado, y nunca se vuelven "
                   "glóbulos rojos. La activación del protocolo de transfusión masiva se registra y no da nada por sí "
                   "sola. Lo ambiguo se pregunta: una transfusión sin producto, un conteo compartido, unidades por "
                   "reservar, dos órdenes en una frase, lo que espera algo. Lo que no es una orden ahora no transfunde "
                   "nada: un resultado, lo recibido antes o en ruta, un rechazo, una pregunta, un plan, un umbral, "
                   "una detención; lo que el motor no hace se devuelve citado. Un envío con sólo lo registrado queda "
                   "como decisión sin que pase un minuto. En «cristaloide en vez de sangre» y «HDA sin reanimación», "
                   "un hemoderivado indicado en la ventana lleva el resultado a lectura docente; la definición, el −3, "
                   "los puntajes y D1–D5 no cambian. Detalle y ANTES/DESPUÉS en docs/TD26_HEMODERIVADOS_Y_C7_06.md."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["family_parser", "family_engine", "generated_engine", "coupled_encounter",
                                "unexecuted_items", "rubric_screening", "faculty_analysis", "rubric_analysis",
                                "language", "report_language", "family_reports"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_blood_products_and_bleeding_orders.py::test_red_cells_are_run_in_the_units_written",
                  "test_blood_products_and_bleeding_orders.py::test_an_unmodelled_product_is_recorded_as_ordered_and_never_becomes_red_cells",
                  "test_blood_products_and_bleeding_orders.py::test_the_protocol_s_activation_is_recorded_and_gives_nothing_by_itself",
                  "test_blood_products_and_bleeding_orders.py::test_a_transfusion_that_names_no_product_is_asked_about",
                  "test_blood_products_and_bleeding_orders.py::test_nothing_the_resident_did_not_order_runs_red_cells",
                  "test_blood_products_and_bleeding_orders.py::test_red_cells_written_as_the_chart_writes_them_run_in_those_units",
                  "test_blood_products_and_bleeding_orders.py::test_two_red_cell_orders_in_one_sentence_are_one_whose_count_is_asked",
                  "test_blood_products_and_bleeding_orders.py::test_a_transfusion_stopped_kept_or_not_given_never_runs_and_is_quoted_back",
                  "test_blood_products_and_bleeding_orders.py::test_one_ratio_or_one_count_for_several_products_is_asked",
                  "test_blood_products_and_bleeding_orders.py::test_an_order_of_only_what_is_recorded_is_the_resident_s_decision_and_takes_no_minute",
                  "test_blood_products_and_bleeding_orders.py::test_crystalloid_with_ordered_plasma_is_the_faculty_s_reading_not_a_silent_met"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-14",
        "date": "2026-09-28",
        "title": "C7-06 y TD-22: medidas de control de hemorragia, acceso intraóseo y prueba de embarazo, por clase y EN/ES",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("C7-06 y TD-22 (ciclo 7, estándar A–J). Cada medida de control de hemorragia («pack the wound», "
                   "«hold pressure», «presión directa sobre la herida», «torniquete», «empaquetar») es su propia orden, "
                   "en el orden escrito, y ninguna se vuelve otra; «control de hemorragia» sin medida pregunta cuál; "
                   "retirar una medida, un taponamiento cardíaco, lo que otro hace o un packing quirúrgico no aplican "
                   "ninguna, y detener el sangrado con una medida es esa medida. El acceso intraóseo se registra como "
                   "tal, con su sitio, y nunca como vía venosa; retirarlo o describirlo no lo instala, y una dosis "
                   "«IO» es la vía de esa dosis. La prueba de embarazo se registra como pedida, sin resultado "
                   "inventado, y no retiene nada. Se leen además las formas naturales del conjunto independiente: el "
                   "plural del equipo, «de una vez», un hallazgo antes de la orden o negado. Sin cambios de "
                   "fisiología, puntajes ni eventos críticos."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["family_parser", "family_engine", "unexecuted_items", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_blood_products_and_bleeding_orders.py::test_each_bleeding_measure_is_its_own_order",
                  "test_blood_products_and_bleeding_orders.py::test_a_measure_named_by_none_is_asked_about_and_never_chosen",
                  "test_blood_products_and_bleeding_orders.py::test_what_only_mentions_a_bleeding_measure_applies_none",
                  "test_blood_products_and_bleeding_orders.py::test_stopping_the_bleeding_with_a_measure_is_the_measure",
                  "test_blood_products_and_bleeding_orders.py::test_a_measure_stopped_is_never_applied",
                  "test_blood_products_and_bleeding_orders.py::test_a_measure_removed_or_converted_is_quoted_back_never_applied",
                  "test_blood_products_and_bleeding_orders.py::test_an_intraosseous_line_is_its_own_access",
                  "test_blood_products_and_bleeding_orders.py::test_an_intraosseous_line_removed_or_described_is_never_placed",
                  "test_blood_products_and_bleeding_orders.py::test_io_after_a_dose_is_that_dose_s_route_never_a_line",
                  "test_blood_products_and_bleeding_orders.py::test_a_pregnancy_test_holds_nothing_and_no_result_is_invented",
                  "test_blood_products_and_bleeding_orders.py::test_the_pregnancy_test_is_read_in_its_natural_forms",
                  "test_blood_products_and_bleeding_orders.py::test_the_forms_of_the_independent_set_are_read",
                  "test_blood_products_and_bleeding_orders.py::test_what_the_new_readings_must_not_turn_into_an_order"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-15",
        "date": "2026-09-28",
        "title": "DF-24: quién confirmó, qué revisión alimenta el radar, la razón de la anulación y el aviso del borrador",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Decisiones docentes DF-24 del ciclo 7 (I-F02 A, L-F02 A, anulada A, retiro A). La exportación del "
                   "perfil dice quién confirmó la rúbrica, como ya lo decía el PDF, sin cambiar ningún número. De un "
                   "mismo encuentro alimenta el radar su revisión confirmada de mayor número, como ya la elegían el "
                   "documento y la pantalla docente: un reloj atrasado ponía una revisión superada; con relojes "
                   "ordinarios nada cambia. El formulario de anulación advierte que la persona residente lee la razón, "
                   "y lo que ve de una observación anulada no cambia. Un borrador sobre una confirmación avisa que no "
                   "retira nada, sin estado «retirada». Ningún puntaje, dominio, promedio ni el método del radar "
                   "cambia."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["rubric_store", "progress_portal", "rubric_portal", "report_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_df24_approved_integrity_changes.py::test_the_export_says_who_confirmed_the_rubric_as_the_pdf_does",
                  "test_df24_approved_integrity_changes.py::test_who_confirmed_changes_no_number",
                  "test_df24_approved_integrity_changes.py::test_a_late_clock_no_longer_puts_a_superseded_revision_in_the_radar",
                  "test_df24_approved_integrity_changes.py::test_two_confirmations_in_the_same_second_take_the_higher_number",
                  "test_df24_approved_integrity_changes.py::test_with_ordinary_clocks_nothing_changes",
                  "test_df24_approved_integrity_changes.py::test_the_void_form_says_the_resident_reads_the_reason",
                  "test_df24_approved_integrity_changes.py::test_what_the_resident_sees_of_a_voided_observation_is_unchanged",
                  "test_df24_approved_integrity_changes.py::test_a_draft_after_a_confirmation_is_said_to_withdraw_nothing",
                  "test_df24_approved_integrity_changes.py::test_no_warning_when_nothing_confirmed_stands_under_the_draft"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-16",
        "date": "2026-09-28",
        "title": "L-F07 B: las 9 composiciones del catálogo de hipoglicemia heredan el C14 NO de su caso de origen",
        "scope": {"level": "variant", "variants": [
            "hypoglycemia_cfg_alcohol_fasting_failed_moderate", "hypoglycemia_cfg_alcohol_fasting_working_moderate",
            "hypoglycemia_cfg_alcohol_fasting_working_severe", "hypoglycemia_cfg_insulin_failed_moderate",
            "hypoglycemia_cfg_insulin_failed_severe", "hypoglycemia_cfg_insulin_working_moderate",
            "hypoglycemia_cfg_sulfonylurea_failed_moderate", "hypoglycemia_cfg_sulfonylurea_failed_severe",
            "hypoglycemia_cfg_sulfonylurea_working_moderate"]},
        "kind": "policy",
        "reason": ("DF-24, L-F07 B (ciclo 7). Sin declaración, C14 quedaba valorable por la transición en las 9 "
                   "composiciones, aunque los 3 casos del banco de los que derivan dicen NO. Cada composición lleva "
                   "ahora la fila C14 de su caso de origen: NO, la misma razón y la firma de su revisión, con "
                   "inherited_from. Sólo se agrega C14. Los casos generados y los encuentros sin caso autorado, como "
                   "PS001, conservan la transición (DF-12); revisar PS001 (D) queda para la revisión de TD/F/C. Las "
                   "composiciones se juegan sólo en el sandbox docente, que no se valora: nada que hoy se valore "
                   "cambia."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE7,
        "affects": {"modules": ["case_assessment_bank"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_df24_approved_integrity_changes.py::test_each_composition_carries_the_c14_row_of_the_bank_case_it_derives_from",
                  "test_df24_approved_integrity_changes.py::test_a_new_composition_encounter_reads_c14_as_declared_no",
                  "test_df24_approved_integrity_changes.py::test_generated_cases_and_encounters_without_a_case_keep_the_transition"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-28-17",
        "date": "2026-09-28",
        "title": "TDFC: TD1, F1, C1 y C3 declarados caso por caso, con su componente observable y lo que queda fuera",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("TDFC-1 a 6 y 8, aprobadas conceptualmente «según las recomendaciones actuales» (ciclo 7, §28), "
                   "se escriben en el banco con el modelo de C14 (§92): borrador, decisión, declaración por caso, "
                   "procedencia y congelada con el encuentro. Son 120 filas en 30 casos: TD1 25 YES / 5 NO, F1 25/5, C1 "
                   "18/12 y C3 10/20. TDFC-6 sigue la recomendación y no el borrador: C3 YES en las dos neumonías y "
                   "en pulmonary_embolism_61m. Cada YES nombra el componente que deja observar y lo que queda fuera del "
                   "encuentro (§30); una NO es no evaluable, nunca una falla. acs_54m_inferior espera DF-20 y conserva "
                   "la transición, igual que los casos generados, los encuentros sin caso autorado y las composiciones "
                   "de hipoglicemia. C4 sigue fuera (§93). Es prospectivo: un encuentro anterior conserva su "
                   "declaración congelada. Sin cambios en casos, eventos, dominios ni puntajes. Tabla: "
                   "docs/tdfc/TDFC_TABLA_FINAL.md."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["tdfc_review", "tdfc_declarations", "case_assessment_bank", "observation_opportunities",
                                "faculty_analysis", "progress_portal", "report_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_tdfc_opportunities.py::test_the_bank_declares_exactly_the_rows_the_approved_decisions_derive",
                  "test_tdfc_opportunities.py::test_the_counts_are_the_totals_the_faculty_approved",
                  "test_tdfc_opportunities.py::test_tdfc_6_is_the_recommendation_not_the_draft",
                  "test_tdfc_opportunities.py::test_a_yes_names_its_component_and_what_stays_outside_and_a_no_its_reason",
                  "test_tdfc_opportunities.py::test_each_row_says_which_decision_settled_it_and_on_what_basis",
                  "test_tdfc_opportunities.py::test_a_new_encounter_freezes_the_rows_and_reads_them_as_declared",
                  "test_tdfc_opportunities.py::test_an_encounter_frozen_before_keeps_the_transition_it_started_with",
                  "test_tdfc_opportunities.py::test_generated_cases_and_encounters_without_a_case_keep_the_transition",
                  "test_tdfc_opportunities.py::test_c4_stays_out_whatever_the_case",
                  "test_observation_opportunities.py::"
                  "test_c14_c4_and_td_f_c_are_declared_and_only_the_pending_case_keeps_the_transition"],
        # The three hypoglycaemia cases now carry their TD/F/C rows: a new version of their declaration.
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "declaration": "new_version"},
    },
    {
        "id": "C-2026-09-28-18",
        "date": "2026-09-28",
        "title": "DF-16a/b/c: una lista de órdenes conserva cada orden; una repetición deja correr su orden",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Registrado en el ciclo 8 (TD-06): el registro no nombraba esta corrección del ciclo 4 (commit "
                   "643a936). En una lista escrita («Monitor, vía venosa y oxígeno por mascarilla a 8 L/min») se "
                   "perdían ítems sin aviso (DF-16a); una orden seguida de su repetición y su condición («salbutamol "
                   "5 mg nbz, repetir cada 20 minutos si persiste») no corría y quedaba sólo el plan (DF-16b); y la "
                   "vía escrita una vez al final de una lista de dosis no llegaba a cada dosis (DF-16c). Se "
                   "corrigió por clase, EN/ES, con la traza verificada; los restos quedaron en KD-01 a KD-14."),
        "authorised_by": ("Instrucción docente del 2026-09-28 que abre el ciclo 4 (DF-16a/b: listas de órdenes, "
                          "orden con repetición y condición)"),
        "affects": {"modules": ["family_parser", "shared_order_language", "unexecuted_items", "language",
                                "report_language", "app"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_lists_and_repeats_keep_every_order.py::test_a_setup_list_keeps_every_item",
                  "test_lists_and_repeats_keep_every_order.py::test_the_order_runs_and_the_repeat_is_its_plan",
                  "test_lists_and_repeats_keep_every_order.py::"
                  "test_a_route_written_after_a_list_of_doses_reaches_each_dose",
                  "test_lists_and_repeats_keep_every_order.py::test_input_execution_and_trace_through_the_real_page"],
    },
    {
        "id": "C-2026-09-28-19",
        "date": "2026-09-28",
        "title": "TD-29: «cuando», «when» y «once» hacen de una orden un plan cuando nombran el estado del paciente",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«When BP drops, give NS 500 mL» y «Cuando baje la PA, bolo SF 500 mL» corrían ahora; «if» y «si» "
                   "ya las guardaban como plan (DF-16b). Ahora «when/whenever/once/as soon as/cuando/en cuanto/una "
                   "vez que/tan pronto como», y «apenas» con subjuntivo, son una condición cuando la cláusula nombra "
                   "un signo vital, un examen o al paciente con un cambio, un umbral o un estado por alcanzar, o "
                   "cuando lo que sigue es el curso del paciente («cuando empeore», «once stable»). Lo que el equipo "
                   "puede hacer («cuando puedas», «as soon as possible»), lo que se espera sin valor por alcanzar "
                   "(«when blood arrives»), un relato y «en cuanto a» se leen como antes. Además: lo que una "
                   "condición manda se guarda aunque el lector no pueda ejecutarlo, si la condición gobierna la "
                   "frase entera; el «if» tras «check/decidir/preguntar» es «whether»; el aviso de reconsulta en su "
                   "propia frase es indicación al paciente. Post hoc, tras el conjunto ciego: la condición sin coma "
                   "que se une a su orden, y el resultado con el valor por alcanzar («when lactate comes back >4»). "
                   "Post hoc, tras la revisión adversarial: un «cuando» dentro de lo que el residente vio no es "
                   "condición («Mareada cuando la PA baja a 80/50, SF 500 ml ev» perdía el suero sin aviso), ni en "
                   "indicativo o en pasado («cuando se acuesta la saturación cae»), ni con el residente o el equipo "
                   "como sujeto («when I examine her»), ni «once again/once more»; «then/luego» y «ahora» separan la "
                   "orden de su repetición condicionada; y la condición reconoce un umbral con cualquier nombre "
                   "(«when FSBG < 60») y el curso que la clase no nombraba («cuando se agote», «when afebrile»). "
                   "Nada que no sea un plan deja de ejecutarse: la comparación con V2 sobre todo texto del "
                   "repositorio se revisó frase por frase (docs/CICLO8_LECTOR.md). "
                   "Post hoc, tras la segunda revisión adversarial: «once» ante una razón o «now» es una dosis "
                   "(«Epinephrine 0.5 mg IM once since she is hypotensive» quedaba como plan); lo que el paciente hace "
                   "seguido de lo que se vio es relato («when she walks her sats drop», «cuando camina la sat baja», "
                   "«when SBP < 90 she gets dizzy»); un umbral hace condición aunque haya una actividad («once she "
                   "ambulates with SpO2 > 92%»); el curso que faltaba («afebril», «una vez controlado», «once tolerating "
                   "PO», «cuando camine»); y el lugar al que volver o el médico del paciente son indicación («Volver a "
                   "SAR si…», «Consultar a su médico si…»)."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle8_reader_classes.py::test_a_condition_on_the_patient_keeps_the_order_as_a_plan",
                  "test_cycle8_reader_classes.py::test_the_order_before_the_condition_runs_and_the_one_after_it_is_the_plan",
                  "test_cycle8_reader_classes.py::test_what_the_team_can_do_a_story_and_the_same_turn_order_now",
                  "test_cycle8_reader_classes.py::test_what_a_condition_leads_to_is_kept_even_when_the_reader_cannot_run_it",
                  "test_cycle8_reader_classes.py::test_if_after_a_verb_of_finding_out_is_whether",
                  "test_cycle8_reader_classes.py::test_return_advice_in_a_sentence_of_its_own_is_advice",
                  "test_cycle8_reader_classes.py::test_a_plan_on_the_patient_runs_nothing_in_the_room",
                  "test_cycle8_reader_classes.py::test_a_when_in_what_the_resident_saw_is_no_condition",
                  "test_cycle8_reader_classes.py::test_the_order_now_runs_and_its_repeat_on_a_condition_is_the_plan",
                  "test_cycle8_reader_classes.py::test_a_condition_the_class_missed_is_a_plan",
                  "test_cycle8_reader_classes.py::test_the_account_of_the_ambulance_stays_one_plan",
                  "test_cycle8_reader_classes.py::test_once_before_a_reason_is_one_dose_given_now",
                  "test_cycle8_reader_classes.py::test_what_the_patient_does_and_what_follows_it_is_told_not_a_condition",
                  "test_cycle8_reader_classes.py::test_a_destination_on_the_patient_s_course_is_a_plan",
                  "test_cycle8_reader_classes.py::test_the_place_to_return_to_and_the_patient_s_own_doctor_are_advice",
                  "test_cycle8_reader_classes.py::test_one_dose_given_now_and_a_put_off_clearance_in_the_room"],
    },
    {
        "id": "C-2026-09-28-20",
        "date": "2026-09-28",
        "title": "TD-30: interconsultas, endoscopía, cultivos y vías escritas sin verbo ya no se pierden",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Surgery consult», «IC a urología», «Endoscopía urgente», «hemocultivos x2» y «2 large-bore IVs» "
                   "se perdían sin aviso. Ahora: la interconsulta escrita como sustantivo es la interconsulta, y "
                   "«cirugía/surgery» es cirugía general (una subespecialidad sigue preguntando cuál); la endoscopía "
                   "pedida es la llamada a gastroenterología, que el motor ya modela; los cultivos con su número y "
                   "sus sitios, y «take», son el examen; la vía nombrada por su número o su calibre es la vía. Lo "
                   "ya hecho, pendiente o respondido no se pide de nuevo. Post hoc, tras el conjunto ciego: "
                   "abreviaturas de servicio («IC uro», «gen surg», «cards»), «urgent scope», «endoscopía alta», «RL» "
                   "como Ringer lactato ante un volumen, «meanwhile/mientras tanto» antes de una orden, y los "
                   "exámenes unidos por «y» que cierra un estado («hemocultivos x2 y urocultivo ya tomados»). Post "
                   "hoc, tras la revisión adversarial: el estado de un examen no se lleva la orden que le sigue "
                   "(«Hemocultivos tomados y ceftriaxona 2 g ev»); el urocultivo se registra como pedido, sin "
                   "resultado, como la prueba de embarazo; una interconsulta pedida con verbo es interconsulta "
                   "aunque algo más esté «ya»; la escrita sin verbo con su estado, su negación o su fecha no se "
                   "pide; tras un alta, una derivación es el plan del paciente; «IC con FE…» es insuficiencia "
                   "cardiaca; «blood cx» son cultivos; los servicios no clínicos se leen como antes; y la "
                   "endoscopía escrita sin verbo pide su urgencia, nunca la de los antecedentes. "
                   "Post hoc, tras la segunda revisión adversarial: la interconsulta sin verbo «después del TAC» o "
                   "contada como hecha en la cláusula siguiente («IC a cirugía, ya la vio», «urgent endoscopy for "
                   "varices, done yesterday») no se pide; «IC a cirugía ya» es ahora, «ya que» es «porque» y «consult "
                   "for recs» la pide."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["family_parser", "family_reports", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle8_reader_classes.py::test_a_consult_written_as_a_noun_is_the_consult",
                  "test_cycle8_reader_classes.py::test_an_endoscopy_asked_for_is_the_call_to_gastroenterology",
                  "test_cycle8_reader_classes.py::test_what_has_happened_or_is_pending_orders_nothing",
                  "test_cycle8_reader_classes.py::test_cultures_with_their_count_are_asked_for_beside_the_antibiotic",
                  "test_cycle8_reader_classes.py::test_a_line_named_by_its_count_or_bore_is_the_line",
                  "test_cycle8_reader_classes.py::test_rl_before_a_volume_is_lactated_ringer",
                  "test_a_route_written_before_the_drug.py::"
                  "test_in_the_meantime_opens_an_order_with_its_own_route_never_the_nasal_one",
                  "test_cycle8_reader_classes.py::test_a_study_s_state_takes_nothing_after_it",
                  "test_cycle8_reader_classes.py::test_a_urine_culture_is_asked_for_beside_the_rest",
                  "test_cycle8_reader_classes.py::test_a_urine_culture_is_recorded_with_no_result",
                  "test_cycle8_reader_classes.py::test_a_consult_asked_for_is_one_whatever_else_is_already_so",
                  "test_cycle8_reader_classes.py::test_a_consult_written_with_its_state_is_not_asked_for",
                  "test_cycle8_reader_classes.py::test_a_referral_after_a_discharge_is_the_patient_s_plan",
                  "test_cycle8_reader_classes.py::test_heart_failure_and_a_non_clinical_consult_hold_nothing",
                  "test_cycle8_reader_classes.py::test_blood_cultures_written_cx_are_not_surgery",
                  "test_cycle8_reader_classes.py::test_an_endoscopy_done_calls_no_one",
                  "test_cycle8_reader_classes.py::test_a_consult_after_something_else_or_already_done_is_not_called",
                  "test_cycle8_reader_classes.py::test_a_consult_now_or_for_recommendations_is_called"],
    },
    {
        "id": "C-2026-09-28-21",
        "date": "2026-09-28",
        "title": "TD-31: la adrenalina IM sin dosis pregunta su dosis en miligramos, nunca una velocidad",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Epinephrine IM now» y «Adrenalina IM ya» se leían como una infusión y el motor preguntaba una "
                   "velocidad en mcg/min. Ahora son la orden intramuscular sin dosis, y el motor pregunta la dosis "
                   "IM en miligramos, como ya hacía con una dosis fuera de rango. También con sólo su concentración "
                   "(«1:1000», «1 mg/mL»), con «epi» ante una vía, una dosis o un goteo, y con la vía escrita antes "
                   "(«IM epi stat», post hoc); el sitio de inyección escrito después es de esa orden. Post hoc, "
                   "tras la revisión adversarial: «epi» es adrenalina sólo con su dosis con unidad o su vía, "
                   "nunca ante un puntaje o un diagnóstico («Epi 8/10 pain», «EPI 1ria»), ni la dosis de otro, "
                   "de antes o de un plan («given by EMS», «20 min ago», «at home», «PRN»). La mitad de "
                   "TD-31 sobre las medidas combinadas pide una decisión y no se tocó."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle8_reader_classes.py::test_an_intramuscular_adrenaline_without_a_dose_is_the_im_order_still_to_be_dosed",
                  "test_cycle8_reader_classes.py::test_a_dosed_im_order_and_an_infusion_read_as_before",
                  "test_cycle8_reader_classes.py::test_the_room_asks_an_undosed_im_adrenaline_its_dose_in_milligrams",
                  "test_cycle8_reader_classes.py::test_an_earlier_or_someone_else_s_epi_is_never_given",
                  "test_cycle8_reader_classes.py::test_epi_before_a_score_or_a_diagnosis_is_not_adrenaline"],
    },
    {
        "id": "C-2026-09-28-22",
        "date": "2026-09-28",
        "title": "TD-32: los residuos de hemoderivados ya no se pierden ni se leen como un pedido",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«2 U. GR» perdía su producto en el punto; «Deactivate MTP» no dejaba registro; «Platelets if "
                   "count < 50» se perdía; «Type and cross pending» pedía otra prueba cruzada; «2 U GR en 2 horas "
                   "c/u» corría en 2 horas en total. Ahora el punto de «U.» no corta la frase; la desactivación del "
                   "protocolo queda registrada como tal (categoría massive_transfusion_stop, con su mensaje en "
                   "ambos idiomas), sin quitar ninguna unidad ya dada; las plaquetas según recuento son un plan; el "
                   "estado de las pruebas cruzadas no es un pedido; el tiempo de cada unidad se suma. Post hoc, "
                   "tras el conjunto ciego: «2u», las horas abreviadas («2 h», «hrs»), el tiempo escrito como su "
                   "propia cláusula y las plaquetas abreviadas («plts», «plaq»). Post hoc, tras la revisión "
                   "adversarial: el punto de «U.» sólo se salta ante glóbulos rojos no nombrados antes («Transfuse "
                   "PRBC 2 U. Platelets if count < 50.» son dos frases); la desactivación preguntada, sugerida o "
                   "escrita como el tiempo de otra cosa no se registra; «to be ready for the OR» es el propósito de "
                   "las pruebas cruzadas, no su estado; el control escrito en horas no es el tiempo del "
                   "tratamiento («con control de PA en 1 h»); y unas unidades que suman más de lo que el "
                   "simulador pasa se preguntan con un mensaje propio, como ya un fluido. "
                   "Post hoc, tras la segunda revisión adversarial: las unidades de otro fármaco no son glóbulos rojos "
                   "(«Insulina 10 U. GR 2 U» perdía la transfusión); una suspensión del PTM negada o pospuesta no se "
                   "registra («Can't stop MTP yet», «Suspender PTM una vez controlado el sangrado» es un plan); el "
                   "estado de las pruebas cruzadas es sólo el escrito junto a ellas («… mientras hemograma pendiente» "
                   "las pide) y no se pregunta como orden ilegible; «c/u» escrito antes del tiempo; y un torniquete «ya "
                   "puesto» no se pone de nuevo."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["family_parser", "family_engine", "unexecuted_items", "rubric_screening", "language",
                                "report_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle8_reader_classes.py::test_the_point_of_u_is_not_a_full_stop",
                  "test_cycle8_reader_classes.py::test_the_protocol_stood_down_is_recorded_and_gives_nothing",
                  "test_cycle8_reader_classes.py::test_platelets_on_a_count_are_a_plan",
                  "test_cycle8_reader_classes.py::test_the_state_of_a_crossmatch_is_not_a_new_one",
                  "test_cycle8_reader_classes.py::test_each_unit_s_time_adds_up",
                  "test_cycle8_reader_classes.py::test_a_point_after_the_count_of_named_red_cells_ends_the_sentence",
                  "test_cycle8_reader_classes.py::test_a_stand_down_asked_or_as_a_time_is_not_recorded",
                  "test_cycle8_reader_classes.py::test_a_crossmatch_with_its_purpose_is_asked_for",
                  "test_cycle8_reader_classes.py::test_when_the_patient_is_checked_is_not_how_long_the_order_runs",
                  "test_cycle8_reader_classes.py::test_units_run_one_after_another_longer_than_the_simulator_runs_are_asked",
                  "test_cycle8_reader_classes.py::test_a_volume_over_hours_is_asked_as_a_fluid_rate_is",
                  "test_cycle8_reader_classes.py::test_another_drug_s_units_are_not_given_to_the_red_cells",
                  "test_cycle8_reader_classes.py::test_a_stand_down_denied_or_put_off_is_not_recorded",
                  "test_cycle8_reader_classes.py::test_a_denied_stand_down_holds_nothing_beside_it",
                  "test_cycle8_reader_classes.py::test_a_crossmatch_s_state_is_only_what_is_written_with_it",
                  "test_cycle8_reader_classes.py::test_the_time_of_each_unit_written_before_the_time",
                  "test_cycle8_reader_classes.py::test_a_tourniquet_already_on_is_not_placed_again"],
    },
    {
        "id": "C-2026-09-28-23",
        "date": "2026-09-28",
        "title": "KD-05: «OK to discharge» y «ok para alta» son un alta; el alta conserva su receta",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«OK to discharge with cardiology follow-up» no se leía (KD-05). Ahora el alta dicha como una "
                   "autorización es un alta, en ambos idiomas, salvo negada o preguntada. Al corregirlo aparecieron "
                   "dos pérdidas del alta anteriores al ciclo: «Discharge home with an EpiPen prescription» tomaba "
                   "toda la cláusula como receta y perdía el alta; y los medicamentos con un régimen para la casa "
                   "listados después del alta se leían como dosis y su pregunta retenía el alta. Ahora el alta corre "
                   "y lo que se lleva el paciente es su receta; los medicamentos de un ingreso no. «w/» es «with». "
                   "Post hoc, tras la revisión adversarial: «OK to d/c IV fluids» es suspender, no un alta; una "
                   "hora, un plazo o una negación después de la autorización la posponen o la niegan («OK to dc "
                   "home after 4 h observation», «OK to discharge: no»), salvo un curso del paciente, que la hace "
                   "plan («OK for d/c home once afebrile»); la autorización de otro servicio es suya («Per "
                   "surgery, OK to discharge»); «alta dosis» no es un alta; lo que se da antes de que el paciente "
                   "se vaya no es receta; y la adrenalina autoinyectable con el alta es su receta. "
                   "El defecto sigue presente en las dos líneas base registradas; el manifiesto no cambia hasta "
                   "que se elija una nueva. "
                   "Post hoc, tras la segunda revisión adversarial, que halló altas ahora donde V2 no hacía nada: una "
                   "hora, una observación, una condición o el servicio que autoriza, en cualquier parte de la oración, "
                   "posponen el alta («OK to dc home in 4 h», «OK para alta post observación de 6 horas», «OK to "
                   "discharge home, pending repeat lactate», «siempre que tolere VO», «OK para alta por urología»); la "
                   "hora del control, la receta y las indicaciones no la posponen; «no need for admission», «but needs "
                   "follow-up» y «pt home» son alta; y el autoinyector «SOS» tras un alta es su receta."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle8_reader_classes.py::test_ok_to_discharge_is_a_discharge",
                  "test_cycle8_reader_classes.py::test_a_denied_or_asked_clearance_is_no_discharge",
                  "test_cycle8_reader_classes.py::test_a_discharge_with_its_prescription_keeps_the_discharge",
                  "test_cycle8_reader_classes.py::test_what_goes_home_with_the_patient_is_a_prescription",
                  "test_cycle8_reader_classes.py::test_an_admission_s_medicines_are_not_prescriptions",
                  "test_cycle8_reader_classes.py::test_a_clearance_that_is_not_a_discharge_now",
                  "test_cycle8_reader_classes.py::test_a_dose_given_before_the_patient_leaves_is_no_prescription",
                  "test_cycle8_reader_classes.py::test_a_consult_and_a_repeated_check_are_not_advice",
                  "test_cycle8_reader_classes.py::test_the_autoinjector_goes_home_and_one_given_now_is_given",
                  "test_cycle8_reader_classes.py::test_a_clearance_put_off_or_given_by_another_service_discharges_no_one_now",
                  "test_cycle8_reader_classes.py::test_a_clearance_with_the_plan_it_sends_home_is_a_discharge_now",
                  "test_cycle8_reader_classes.py::test_an_autoinjector_for_when_it_is_needed_goes_home_with_the_patient"],
    },
    {
        "id": "C-2026-09-28-24",
        "date": "2026-09-28",
        "title": "Deuda menor del ciclo 8: TD-23, TD-25, TD-27 y TD-28",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("TD-23: en español, la ecografía del infarto decía «mildly reducido contraction»; ahora cada "
                   "frase de movilidad parietal se dice entera en español, y también los avisos de intervención "
                   "urgente y de anulación docente. TD-25: la prueba «reperfusion prevents the block and the "
                   "arrest» se llama por lo que comprueba. TD-27: una racha de miles de espacios tardaba segundos "
                   "(14 s con 8000); ahora se lee como un espacio, en 1 ms. TD-28: una pregunta cita la orden como "
                   "el residente la escribió («Pasa pipetazo 4,5 g EV»), no la versión normalizada «administrar "
                   "pipetazo 4.5 g ev». Sin cambios en lo que se ejecuta."),
        "authorised_by": INSTRUCTION_2026_09_28_CYCLE8,
        "affects": {"modules": ["language", "family_parser", "test_acs_reperfusion"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_acs_reperfusion.py::test_reperfusion_prevents_the_arrest_and_the_shock",
                  "test_spanish_orders.py::test_an_unreadable_order_with_a_dose_is_quoted_back",
                  "test_cycle8_minor_debt.py::test_the_wall_motion_of_an_occlusion_is_said_whole_in_spanish",
                  "test_cycle8_minor_debt.py::test_the_urgent_and_override_notices_are_said_in_spanish",
                  "test_cycle8_minor_debt.py::test_a_long_run_of_spaces_is_read_at_once",
                  "test_cycle8_minor_debt.py::test_a_question_quotes_the_order_as_it_was_written"],
    },
    {
        "id": "C-2026-09-29-01",
        "date": "2026-09-29",
        "title": "TD-39: un alta para más tarde es un plan de destino, registrado y no realizado ahora",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Un alta con su propio plazo («Discharge home in 2 hours», «Alta en 2 horas», «alta mañana»), tras "
                   "una observación o un resultado («Observe 6 h then discharge home», «Observar 4 horas y luego "
                   "alta», «Discharge after repeat troponin», «Alta tras 6 horas de observación») o con un plazo "
                   "escrito después («Alta, mañana») se daba ahora, en el V2, en 939978a y en el ciclo 8, y cerraba el "
                   "encuentro con el alta que dispara los eventos críticos definidos sobre ella. Ahora es un plan de "
                   "destino: se registra con las palabras del residente, no se realiza y el Trace lo distingue de un "
                   "alta realizada. El alta condicional se dice igual. «OK to discharge…» aplazado, que se perdía sin "
                   "aviso, es el mismo plan. Lo pedido para ahora en la misma oración corre; la observación de D4 que el "
                   "alta espera corre; una reevaluación seguida de «y luego alta» ya no se traga el alta ni le presta "
                   "su verbo. El alta inmediata, negada, preguntada o de otro servicio no cambia."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["family_parser", "unexecuted_items", "language", "report_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_an_immediate_discharge_still_runs",
                  "test_cycle9_prevalidation_hardening.py::test_a_discharge_for_later_is_a_disposition_plan_not_a_discharge_now",
                  "test_cycle9_prevalidation_hardening.py::test_a_denied_asked_or_someone_else_s_discharge_runs_nothing",
                  "test_cycle9_prevalidation_hardening.py::test_what_is_ordered_for_now_runs_beside_the_plan",
                  "test_cycle9_prevalidation_hardening.py::test_the_plan_keeps_the_resident_s_words",
                  "test_cycle9_prevalidation_hardening.py::test_a_planned_discharge_does_not_close_the_encounter_and_the_trace_says_it_is_a_plan",
                  "test_cycle9_prevalidation_hardening.py::test_an_immediate_discharge_still_closes_it",
                  "test_cycle9_prevalidation_hardening.py::test_a_planned_discharge_is_no_executed_discharge_for_the_critical_events"],
    },
    {
        "id": "C-2026-09-29-02",
        "date": "2026-09-29",
        "title": "TD-34: una reevaluación en horas espera sus minutos: «Reassess in 1 h» son 60, nunca 0",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Reevaluar en 1 h», «Reassess in 1 hr» o «en 2 h» corrían a los 0 minutos, sin aviso: el tiempo no "
                   "avanzaba y el residente veía al paciente como si no hubiera pasado nada. «1 hour» o «1,5 horas» "
                   "preguntaban los minutos. Ahora el intervalo se lee en minutos u horas (h, hr, hrs, hora, hour, "
                   "media hora, una hora y media, 1 h 30 min) y un solo valor, los minutos, va al motor, al reloj y al "
                   "Trace. La «h» es hora sólo después de un número; un intervalo que no se lee se pregunta, nunca se "
                   "toma como «ahora». El motor sigue aceptando de 0 a 120 minutos."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_the_interval_is_its_minutes",
                  "test_cycle9_prevalidation_hardening.py::test_an_interval_it_cannot_read_is_asked_never_taken_as_now",
                  "test_cycle9_prevalidation_hardening.py::test_one_hour_is_sixty_minutes_on_the_clock_and_in_the_record"],
    },
    {
        "id": "C-2026-09-29-03",
        "date": "2026-09-29",
        "title": "TD-36: un tratamiento recibido antes de la atención del residente es historia, no una orden",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Una dosis escrita antes de quien la dio se daba de nuevo («Epinephrine 0.5 mg IM given by EMS», «NS 1 L "
                   "given en route», «Adrenalina 0,5 mg IM dada por SAMU») o se preguntaba como orden del residente "
                   "(«Aspirin 300 mg given by EMS» retenía la adrenalina escrita al lado); lo que el paciente «ya "
                   "recibió» se perdía, y la difenhidramina del SAMU quedaba como decisión del residente. Ahora es "
                   "tratamiento previo, según lo informado: se registra con qué, dosis, vía, quién y cuándo, nunca se "
                   "administra ni es orden del residente, para cualquier fármaco, fluido, hemoderivado o medida. El "
                   "verbo propio del residente («give», «repeat», «continue») o «now» lo hacen su orden."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["family_parser", "unexecuted_items", "language", "report_language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_a_treatment_received_before_is_history_never_given_again",
                  "test_cycle9_prevalidation_hardening.py::test_the_resident_s_order_beside_it_runs",
                  "test_cycle9_prevalidation_hardening.py::test_the_resident_s_own_order_is_still_theirs",
                  "test_cycle9_prevalidation_hardening.py::test_what_was_received_is_recorded_with_its_dose_route_and_source",
                  "test_cycle9_prevalidation_hardening.py::test_it_is_never_given_nor_the_resident_s_decision"],
    },
    {
        "id": "C-2026-09-29-04",
        "date": "2026-09-29",
        "title": "TD-33: para la regla de sobrecarga en trauma, sólo la sangre repone el déficit hemorrágico",
        "scope": {"level": "family", "family": "trauma"},
        "kind": "clinical_decision_applied",
        "reason": ("Residuo de TD-21: con el sangrado controlado y la pérdida «repuesta» con cristaloide (torniquete + 3 L "
                   "de SF), transfundir 2 U disparaba la sobrecarga, porque la regla contaba el cristaloide como "
                   "reposición del déficit. Decisión docente del ciclo 9 (TD-33 aprobado): para esa regla sólo la "
                   "sangre repone el déficit. El cristaloide conserva sus efectos hemodinámicos en la fisiología; la "
                   "sobretransfusión real después de reponer el déficit con sangre se sigue detectando. No cambian la "
                   "fisiología general de fluidos, la hemoglobina, los eventos críticos, el −3 ni la rúbrica."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["trauma_hemorrhage"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_crystalloid_before_blood_no_longer_makes_appropriate_blood_an_overload",
                  "test_cycle9_prevalidation_hardening.py::test_a_real_overtransfusion_after_the_loss_is_replaced_is_still_one",
                  "test_cycle9_prevalidation_hardening.py::test_the_crystalloid_keeps_its_haemodynamic_effect",
                  "test_transfusion_overload.py::test_once_the_bleeding_is_controlled_and_the_loss_replaced_more_blood_overloads_again"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-05",
        "date": "2026-09-29",
        "title": "DF-20 cerrado sin cambios: acs_54m_inferior declara TD1, F1, C1 y C3",
        "scope": {"level": "variant", "family": "acs", "variants": ["acs_54m_inferior"]},
        "kind": "clinical_decision_applied",
        "reason": ("DF-20 se cierra sin cambiar la fisiología del caso: un compromiso fisiológico del VD puede coexistir con "
                   "un POCUS cualitativo de urgencias normal o no diagnóstico; el tamaño y la función del VD, la VCI y el "
                   "modelo hemodinámico no cambian y su C14 sigue NO. Sus filas TDFC dejan de esperar y son las que ya "
                   "derivaban las decisiones aprobadas (TD1, F1 y C1 YES, esta por TDFC-5; C3 NO), escritas sobre la "
                   "fisiología, el monitor y el ECG, nunca sobre el POCUS. La tabla final y la matriz se regeneraron; "
                   "los totales son los aprobados (26/5, 26/5, 19/12 y 10/21). Un encuentro anterior conserva la "
                   "transición con que se congeló."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["tdfc_declarations", "tdfc_review", "case_assessment_bank"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_acs_54m_inferior_declares_the_rows_the_approved_decisions_derived",
                  "test_cycle9_prevalidation_hardening.py::test_none_of_its_rows_rests_on_the_pocus",
                  "test_cycle9_prevalidation_hardening.py::test_a_new_encounter_freezes_its_rows_as_declared",
                  "test_tdfc_opportunities.py::test_the_counts_are_the_totals_the_faculty_approved",
                  "test_tdfc_opportunities.py::test_the_published_final_table_is_the_bank_s"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-06",
        "date": "2026-09-29",
        "title": "DF-23 fila 4a: el pulmón del POCUS de acs_70f_left_main dice lo que dicen su examen y su radiografía",
        "scope": {"level": "variant", "family": "acs", "variants": ["acs_70f_left_main"]},
        "kind": "clinical_decision_applied",
        "reason": ("El POCUS decía «No B-lines; A-line pattern bilaterally», el valor por defecto, frente a crépitos "
                   "basales en el examen, congestión leve en la radiografía y «hypoperfusion and congestion» como rasgo "
                   "clave. Se aplica el texto propuesto en el ciclo 7: «Scattered B-lines at both bases; no diffuse "
                   "B-line pattern», con su borrador en español «Líneas B dispersas en ambas bases; sin patrón difuso de "
                   "líneas B». No cambian el desafío de decisión, el objetivo de manejo, la fila C14, TDFC, los eventos "
                   "críticos ni la fisiología; las filas 4b, 6, 7 y 8 siguen en la cola. El español del caso vuelve a "
                   "esperar la revisión docente donde estaba aprobado: no se registra ninguna aprobación."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["clinical_cases", "case_text"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_the_left_main_case_s_pocus_lungs_agree_with_its_examination_and_film",
                  "test_cycle9_prevalidation_hardening.py::test_its_spanish_draft_says_the_same_and_waits_for_review"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-07",
        "date": "2026-09-29",
        "title": "Revisión adversarial del ciclo 9: lo que halló en TD-39, TD-34 y TD-36, corregido dentro de su clase",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Una revisión independiente con 130 frases preregistradas no halló ninguna fila peor que el ciclo 8; "
                   "sus 54 frases posteriores hallaron tres regresiones y fallas de la misma clase, corregidas según "
                   "§90. Regresiones: «Alta ahora tras 6 h de observación» (el «ahora» explícito vuelve a dar el alta "
                   "ahora; una espera o condición escrita después, «OK to discharge now, pending repeat lactate», "
                   "sigue siendo un plan) y «Tras 3 nebulizaciones PEF 80%, alta con prednisona» (un valor medido sin umbral ni espera "
                   "declarada es un paso cumplido). «Tras 6 h de observación sin incidencias, alta» sigue como plan: una "
                   "espera de duración declarada es una espera. Altas falsas de TD-39: un reloj de cuatro cifras («at "
                   "1800») y un plazo al final de lo que el alta manda a casa («con EpiPen en 2 horas»), salvo que ese "
                   "plazo sea de un control, una dosis o un inicio. Readministración de TD-36 (adrenalina y "
                   "corticoides): dónde se dio antes de urgencias («given at OSH», «dada en su centro de salud», «at "
                   "work») y hace cuánto («given 20 min ago», «hace 20 minutos») la hacen tratamiento previo; una orden "
                   "que nombra otra dosis («última dosis hace 20 min») sigue siendo del residente. TD-34: «1 h 30» y "
                   "«1h30» son 90 minutos, no 60. Lo demás que halló (vocabulario «d/c», «repeat», «20'», órdenes "
                   "retenidas por un fragmento) es previo al ciclo 9 y queda como deuda."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_the_forms_the_review_found_are_plans_too",
                  "test_cycle9_prevalidation_hardening.py::test_a_discharge_now_the_review_found_still_runs",
                  "test_cycle9_prevalidation_hardening.py::test_the_interval_is_its_minutes",
                  "test_cycle9_prevalidation_hardening.py::test_where_and_how_long_ago_it_was_given_make_it_history_too",
                  "test_cycle9_prevalidation_hardening.py::test_an_order_that_names_an_earlier_dose_is_still_the_resident_s",
                  "test_cycle9_prevalidation_hardening.py::test_how_long_ago_is_kept_as_its_time",
                  "test_cycle9_prevalidation_hardening.py::test_the_review_s_epinephrine_given_elsewhere_is_not_given_again_and_its_timed_discharge_waits"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-08",
        "date": "2026-09-29",
        "title": "Segunda revisión del ciclo 9: lo que halló en las correcciones de la primera, corregido",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Una revisión pequeña e independiente de las correcciones de C-2026-09-29-07 (70 frases "
                   "preregistradas) halló 0 CRITICAL y 8 HIGH. Frente al lector anterior a esas correcciones, cinco eran "
                   "regresiones suyas y se corrigen: «immediately after completing 6 h of observation» es una espera, "
                   "no «ahora»; una condición escrita después del «ahora» («siempre que tolere la vía oral», «provided "
                   "she stays asymptomatic») sigue haciendo un plan; una espera escrita en palabras («Tras una hora de "
                   "observación con SatO2 97%») es una espera; lo que el alta manda a casa («con prednisona hasta "
                   "completar 5 días») no es condición del alta; y una orden y el relato de otra dosis a cada lado de un "
                   "guion («Top up aspirin to 300 mg - 81 mg given at urgent care») no son un solo relato: se pregunta, "
                   "como antes. Una más, anterior al ciclo y de la clase de TD-39, también: lo visto entre una espera y "
                   "el alta pertenece a la espera («After four hours of observation, BP 118/72, discharge home»). Lo "
                   "MEDIUM y LOW que halló queda como deuda (KD-20 a KD-24)."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["family_parser"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_cycle9_prevalidation_hardening.py::test_the_forms_the_review_found_are_plans_too",
                  "test_cycle9_prevalidation_hardening.py::test_a_discharge_now_the_review_found_still_runs",
                  "test_cycle9_prevalidation_hardening.py::test_an_order_and_an_account_of_another_dose_are_not_one_account"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-09",
        "date": "2026-09-29",
        "title": "La prueba de la sala y el banco de imágenes pasaba o fallaba según el caso sorteado",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La suite completa del ciclo 9 halló test_image_bank_portal::test_a_residents_encounter_room_uses_the_"
                   "bank fallando una vez de cada tres, sin cambios. La sala abre un caso al azar; si su apariencia es "
                   "una que el generador de imágenes no dibuja con fiabilidad (mascarilla con reservorio, o sudor marcado "
                   "en piel oscura, decisión docente 6), el banco responde UNRENDERABLE antes de mirar la configuración, "
                   "y la prueba sólo aceptaba CONFIG o NOT_ALLOWED. La respuesta es la correcta: la prueba la acepta. "
                   "El código de la aplicación no cambia."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE9,
        "affects": {"modules": ["test_image_bank_portal"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_image_bank_portal.py::test_a_residents_encounter_room_uses_the_bank"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-10",
        "date": "2026-09-29",
        "title": "TEP: el shock obstructivo atribuible indica la trombólisis de inmediato; la noradrenalina sola nunca",
        "scope": {"level": "family", "family": "pulmonary_embolism"},
        "kind": "clinical_decision_applied",
        "reason": ("D revisada. Un shock obstructivo atribuible al TEP (PAS < 90, o un vasopresor que la necesita "
                   "para sostener 90, con al menos un signo de hipoperfusión: conciencia alterada, periferia con llene "
                   "de 3,5 s o más, lactato interno > 2 mmol/L) cumple el criterio desde la llegada o cuando aparece. "
                   "Sin hipoperfusión, la hipotensión cuenta 15 minutos completos y consecutivos; una recuperación "
                   "real reinicia la cuenta. Iniciar noradrenalina no crea la indicación. La presión se atribuye antes "
                   "de redondear y separa las caídas por fármacos y el sangrado tras la lisis. Cada orden se juzga con "
                   "el estado de su minuto; una segunda dosis queda registrada como repetición. Cada trombolítico "
                   "lleva su motivo estructurado (versión 2) y el tamizaje de pe_unindicated_thrombolysis lo lee; un "
                   "registro anterior se lee con la regla de su tiempo. Quedan aparte la farmacología de la lisis no "
                   "indicada, la seguridad de repetir dosis y la redacción de D3, C1 y TDFC. "
                   "docs/PULMONARY_EMBOLISM_MAGNITUDES.md."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["pe_obstruction", "family_engine", "generated_pe", "coupled_encounter",
                                "rubric_screening", "management_trace_analysis", "language", "generated_case",
                                "generated_pe_consistency"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_obstruction.py::test_one_sign_of_hypoperfusion_makes_a_hypotension_obstructive_shock_at_once",
                  "test_pe_obstruction.py::test_the_clock_counts_only_consecutive_minutes",
                  "test_pe_obstruction.py::test_starting_norepinephrine_creates_no_indication",
                  "test_pe_obstruction.py::test_a_pressure_held_up_by_a_vasopressor_it_needs_still_counts",
                  "test_pe_obstruction.py::test_a_drug_induced_drop_keeps_its_effect_and_is_not_the_embolism_s_shock",
                  "test_pe_obstruction.py::test_bleeding_after_a_thrombolytic_is_not_the_embolism_s_shock",
                  "test_pe_obstruction.py::test_a_persisting_shock_does_not_make_a_second_dose_indicated",
                  "test_pe_obstruction.py::test_each_thrombolytic_summary_carries_its_basis_minute_and_data",
                  "test_generated_pe.py::test_starting_a_vasopressor_creates_no_indication",
                  "test_generated_pe.py::test_thrombolysis_in_obstructive_shock_dissolves_the_obstruction",
                  "test_pe_thrombolysis_screening.py::test_a_vasopressor_she_did_not_need_no_longer_hides_the_event",
                  "test_pe_thrombolysis_screening.py::test_a_recorded_basis_excludes_the_event",
                  "test_pe_thrombolysis_screening.py::test_an_old_record_keeps_the_rule_of_its_own_time"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-11",
        "date": "2026-09-29",
        "title": "DC1: la conciencia escrita al llegar es la que el motor muestra, sin volver a leerla",
        "scope": {"level": "variant", "variants": ["bradycardia_ccb_68m", "pulmonary_edema_58m", "pulmonary_edema_75f",
                                                   "hypoglycemia_28m", "hypoglycemia_54m_thiamine"]},
        "kind": "clinical_decision_applied",
        "reason": ("Cinco casos llegaban con una conciencia escrita mejor que la que el umbral del motor da a sus "
                   "valores, y al minuto 1 el motor la reescribía sin cambio fisiológico (Alert a Drowsy con PAS 74 o "
                   "SpO₂ 81-84; Drowsy a Obtunded con glucosa 32-34). Ahora el encuentro fija al empezar sólo los "
                   "umbrales que su llegada ya cruzaba, entre el valor de llegada y el umbral siguiente que se "
                   "mantiene; compara antes de redondear y deja un nivel peor que el de llegada sólo pasado un margen "
                   "(PAS 2, SpO₂ 1, glucosa 1 mg/dL). Mejorar más allá de la llegada usa el umbral de siempre. Se "
                   "conservan el deterioro real, la convulsión y el estado postictal, la sedación, la intubación y la "
                   "recuperación; una glucosa mejor ya no muestra un paciente peor. Los otros 26 casos no llevan ancla "
                   "y leen igual que antes; un encuentro empezado antes conserva su regla."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["family_engine", "hypoglycemia_battery"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_arrival_consciousness.py::test_the_first_minutes_show_the_consciousness_written_at_arrival",
                  "test_arrival_consciousness.py::test_only_the_arrivals_that_needed_it_carry_an_anchor",
                  "test_arrival_consciousness.py::test_a_value_hovering_at_a_threshold_does_not_flicker",
                  "test_arrival_consciousness.py::test_a_real_fall_in_pressure_still_takes_consciousness_down",
                  "test_arrival_consciousness.py::test_a_better_glucose_never_shows_a_worse_patient",
                  "test_arrival_consciousness.py::test_a_seizure_and_its_post_ictal_state_are_untouched",
                  "test_arrival_consciousness.py::test_an_encounter_started_before_the_rule_keeps_the_rule_it_began_with",
                  "test_hypoglycemia_battery.py::test_the_arrival_consciousness_is_what_the_engine_shows_at_minute_one"],
        # The two anchored hypoglycaemia cases: the arrival reads as written, and the
        # engine state carries the anchor, so every script that runs the engine changes.
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_54m_thiamine"],
                         "scripts": ["admission", "double_ampoule", "early_discharge", "ed_observation", "examinations", "existing_line_dextrose", "failed_line_then_new_line", "glucagon_im", "glucagon_iv_existing_line", "infusion_after_ampoule", "infusion_existing_line", "intraosseous_dextrose", "new_line_then_dextrose", "octreotide_iv_existing_line", "octreotide_sc", "oral_after_recovery", "thiamine_then_dextrose", "untreated"]},
    },
    {
        "id": "C-2026-09-29-12",
        "date": "2026-09-29",
        "title": "POCUS de la HDA: la VCI y el VI leen el llenado que el motor modela, no el volumen acumulado",
        "scope": {"level": "variant", "variants": ["gi_bleed_57m", "gi_bleed_72f"]},
        "kind": "clinical_decision_applied",
        "reason": ("DF-23 fila 11 (VCI y VI en la HDA). La VCI se leía del volumen acumulado (≥ 500 mL: 1,5 cm; ≥ "
                   "1500 mL: 2,0 cm) y el VI nunca cambiaba: tras 1 L de cristaloide y una hora la paciente estaba "
                   "peor que al llegar (80/50) con una VCI «1,5 cm», y tras 2 U el VI seguía «casi obliterado». Ahora "
                   "ambos leen la circulación de la familia, que ya integra la reposición, el sangrado que sigue y el "
                   "cristaloide que dejó los vasos, y que un vasopresor no cambia: una escala de vacío a lleno en la "
                   "que cada caso entra por su hallazgo escrito y se mueve una posición por cada 0,30 de circulación "
                   "(parámetro docente). La cavidad y la contracción van separadas: llenar termina la obliteración y "
                   "la contracción sigue hiperdinámica hasta que la recuperación que alivia la taquicardia está en "
                   "curso (alivio ≥ 0,5). Con presión positiva se conserva el diámetro y la variación respiratoria no "
                   "se evalúa. Las otras familias conservan su regla. Textos nuevos con su español."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["family_engine", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_gi_bleed_pocus.py::test_the_arrival_scan_is_the_one_the_case_wrote",
                  "test_gi_bleed_pocus.py::test_blood_fills_the_cava_and_ends_the_obliteration_without_calming_the_heart",
                  "test_gi_bleed_pocus.py::"
                  "test_the_contraction_settles_only_once_the_bleeding_is_controlled_and_the_patient_recovers",
                  "test_gi_bleed_pocus.py::test_crystalloid_that_leaves_the_vessels_leaves_the_cava_empty_again",
                  "test_gi_bleed_pocus.py::test_bleeding_that_goes_on_empties_the_cava",
                  "test_gi_bleed_pocus.py::test_a_vasopressor_raises_the_pressure_without_filling_anything",
                  "test_gi_bleed_pocus.py::test_positive_pressure_keeps_the_diameter_and_withholds_the_respiratory_variation",
                  "test_gi_bleed_pocus.py::test_other_families_keep_their_own_rule",
                  "test_gi_bleed_pocus.py::test_every_recomputed_finding_is_said_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-13",
        "date": "2026-09-29",
        "title": "TD-31: las medidas sobre una fuente externa no se suman; el registro dice si el sangrado disminuye o se detiene",
        "scope": {"level": "family", "family": "trauma"},
        "kind": "clinical_decision_applied",
        "reason": ("Resto de TD-31. Cada medida sumaba su control (0,75) hasta el tope: mantener o reformular la "
                   "compresión, o taponar con compresión, llegaba al nivel del torniquete y el sangrado arterial se "
                   "detenía (0 mL/min); y la sala decía «controlled» tanto para una compresión como para un "
                   "torniquete. Ahora una fuente conserva la mejor medida aplicada, nunca una suma: la compresión "
                   "repetida, mantenida o reformulada no agrega control y el taponamiento con compresión es una sola "
                   "intervención (36 mL/min en trauma_limb_hemorrhage_27m); sólo una técnica más eficaz lo sube (el "
                   "torniquete detiene la fuente). Magnitudes sin cambio y provisionales (compresión y taponamiento "
                   "0,75; torniquete 1,0). El registro dice «reduced, not stopped», «stopped» o que la medida no "
                   "agrega control, en inglés y en español; un registro anterior conserva sus palabras. El tamizaje "
                   "lee la acción, nunca el nivel: trauma_no_hemorrhage_control da lo mismo que antes."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["trauma_hemorrhage", "family_engine", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_hemostasis_is_not_a_sum.py::test_pressure_held_again_adds_no_control",
                  "test_hemostasis_is_not_a_sum.py::test_packing_with_pressure_is_one_intervention_written_together_or_apart",
                  "test_hemostasis_is_not_a_sum.py::test_a_more_effective_technique_still_raises_the_control",
                  "test_hemostasis_is_not_a_sum.py::test_a_tourniquet_alone_stops_it_and_pressure_after_it_changes_nothing",
                  "test_hemostasis_is_not_a_sum.py::test_the_record_says_reduced_or_stopped_in_both_languages",
                  "test_hemostasis_is_not_a_sum.py::test_the_scoring_reads_the_action_never_the_level",
                  "test_blood_products_and_bleeding_orders.py::test_each_bleeding_measure_acts_and_is_said_as_written"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-14",
        "date": "2026-09-29",
        "title": "Hipoglicemia DC2–DC5: la falla es de la vía, no de la glucosa en bolo",
        "scope": {"level": "family", "family": "hypoglycemia"},
        "kind": "clinical_decision_applied",
        "reason": ("Un solo mecanismo (glucose_rescue 2.0). DC2: las 12 configuraciones declaran al llegar la misma "
                   "cánula en el antebrazo izquierdo, sin decir si funciona (28m y 76f no traen paramédicos en su "
                   "relato, así que no se nombra quién la puso); una vía nueva se instala y se dice igual con o sin "
                   "falla; nada dice «replaced» ni «What is given now reaches»; la falla se descubre en el sitio (una "
                   "observación al primer uso y la región «Vascular access» del control Examinar, disponible desde "
                   "la llegada) y en una respuesta que no alcanza; el 15 % queda en el registro técnico. DC4: por la "
                   "cánula fallida llega el 15 % de lo que corre por ella -- bolo, infusión y medicamentos "
                   "endovenosos --; lo IM, SC, IN y oral no pasa por ella. La glucosa actúa en proporción; el "
                   "glucagón y el octreótido conservan su efecto modelado y el registro dice que es una decisión "
                   "farmacológica pendiente (DC4-F); la tiamina sólo se registra, sin efecto ni cambio de peso. DC3: "
                   "una dosis intraósea válida instala su aguja con su minuto, sin sitio inventado ni orden propia, "
                   "llega entera y no repara la cánula; las vías no soportadas (glucagón u octreótido IO) siguen "
                   "rechazadas. DC5: una infusión que corre por la cánula de llegada pasa a la vía siguiente con su "
                   "acceso, velocidad y minuto; una detenida no se reinicia y nada se repite para compensar. Un "
                   "encuentro empezado con 1.0 conserva su regla. El lector no cambia."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["glucose_rescue", "family_engine", "arrival_brief", "hypoglycemia_battery",
                                "hypoglycemia_catalog", "language"],
                    "versions": {"glucose_rescue": {"from": "1.0", "to": "2.0"}}},
        "clinical_relevance": "clinical",
        "tests": ["test_hypoglycemia_lines.py::test_every_configuration_declares_the_same_cannula_and_never_its_state",
                  "test_hypoglycemia_lines.py::test_a_new_line_is_placed_and_said_the_same_whether_the_old_one_runs",
                  "test_hypoglycemia_lines.py::test_the_share_that_arrives_stays_in_the_technical_record",
                  "test_hypoglycemia_lines.py::test_the_site_can_be_examined_before_anything_is_given",
                  "test_hypoglycemia_lines.py::test_using_the_failed_line_shows_at_the_site_once_and_stays_on_examination",
                  "test_hypoglycemia_lines.py::test_the_infusion_through_the_failed_line_arrives_only_in_part",
                  "test_hypoglycemia_lines.py::test_what_does_not_run_through_a_line_does_not_depend_on_it",
                  "test_hypoglycemia_lines.py::test_glucagon_through_the_failed_line_keeps_its_modelled_effect_and_says_why",
                  "test_hypoglycemia_lines.py::test_thiamine_is_recorded_as_given_where_it_went_and_does_nothing_else",
                  "test_hypoglycemia_lines.py::"
                  "test_a_valid_intraosseous_dose_places_its_needle_with_its_minute_and_no_invented_site",
                  "test_hypoglycemia_lines.py::test_the_needle_never_repairs_the_cannula",
                  "test_hypoglycemia_lines.py::test_a_route_the_drug_does_not_have_is_not_widened",
                  "test_hypoglycemia_lines.py::test_a_running_infusion_moves_to_the_new_line_with_its_access_rate_and_minute",
                  "test_hypoglycemia_lines.py::test_a_stopped_infusion_stays_stopped",
                  "test_hypoglycemia_lines.py::test_an_encounter_begun_under_1_0_keeps_its_rule",
                  "test_hypoglycemia_battery.py::test_the_failed_line_holds_back_everything_that_runs_through_it",
                  "test_blood_products_and_bleeding_orders.py::test_the_intraosseous_line_is_its_own_access_and_repairs_nothing"],
        # Every catalogued encounter now carries its arrival cannula, and a new line is
        # placed in a working configuration too: every script that runs the engine changes.
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "scripts": ["admission", "double_ampoule", "early_discharge", "ed_observation", "examinations", "existing_line_dextrose", "failed_line_then_new_line", "glucagon_im", "glucagon_iv_existing_line", "infusion_after_ampoule", "infusion_existing_line", "intraosseous_dextrose", "new_line_then_dextrose", "octreotide_iv_existing_line", "octreotide_sc", "oral_after_recovery", "thiamine_then_dextrose", "untreated"]},
    },
    {
        "id": "C-2026-09-29-15",
        "date": "2026-09-29",
        "title": "acs_70f_left_main: el VI de llegada dice el grado leve que el modelo mantiene",
        "scope": {"level": "variant", "variants": ["acs_70f_left_main"]},
        "kind": "text",
        "reason": ("El POCUS de llegada decía «Globally reduced contraction» sin grado, y los controles del modelo "
                   "dicen «Contraction is globally mildly reduced»: el grado era leve desde la llegada (lv_function "
                   "0,82, una posición docente del modelo y nunca una fracción de eyección de 82 %). La llegada dice "
                   "ahora «Globally mildly reduced contraction without a single focal defect» y su español "
                   "«Contracción globalmente levemente disminuida sin un defecto focal único»; el hallazgo docente, "
                   "«Globally mildly reduced contraction on POCUS». Leve, no moderado: el grado del modelo no se "
                   "recalibra por la congestión ni la hipoperfusión, y el eje de congestión no se toca. Como cambió "
                   "un pasaje, la traducción del caso vuelve a revisión docente antes de usarse en la sala."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["clinical_cases", "case_text"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_acs_left_main_arrival.py::test_the_arrival_scan_names_the_grade_the_model_keeps",
                  "test_acs_left_main_arrival.py::test_the_spanish_says_the_same_grade"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-16",
        "date": "2026-09-29",
        "title": "§154AB: el residente lee el foco de aprendizaje de un encuentro después de la revisión docente",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Antes, el foco (el desafío) se mostraba al residente al cerrar el encuentro, antes de la revisión. "
                   "Ahora lo lee cuando un docente revisó el encuentro (rúbrica u observación confirmada, la regla con "
                   "que ya se publican sus páginas); antes ve que se comparte tras la revisión. Vale para el cierre, la "
                   "revisión guardada y la copia de su registro (challenge_id vacío hasta la revisión). El docente y el "
                   "administrador lo ven siempre. No cambia ninguna evaluación ni el encuentro."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["resident_pages", "curriculum_runtime", "resident_portal"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_learning_focus_waits_for_review.py::test_the_resident_reads_it_only_after_review_and_faculty_always",
                  "test_learning_focus_waits_for_review.py::test_the_copy_of_the_record_names_the_target_only_once_reviewed",
                  "test_learning_focus_waits_for_review.py::test_the_close_screen_keeps_it_from_the_resident_and_shows_it_to_faculty"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-17",
        "date": "2026-09-29",
        "title": "TD-41: abrir una página o un PDF lee las traducciones guardadas; sólo el pedido del lector traduce",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Con clave configurada, la revisión del encuentro y los PDF docentes pedían al proveedor la traducción "
                   "de lo no traducido al cargar la página. Ahora abrir, recargar, revisar o generar un PDF lee sólo lo "
                   "guardado para ese contenido e idioma; lo que falta se muestra en inglés, el documento lo dice y su "
                   "lector puede pedirlo: ese pedido traduce una vez sólo lo que falta y lo guarda. Si el original "
                   "cambió, la traducción queda desactualizada hasta un nuevo pedido; nunca se regenera sola. El original "
                   "inglés sigue siendo el registro."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["prose_translation", "management_trace_portal", "faculty_portal", "resident_portal",
                                "portfolio"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_translations_are_asked_for.py::test_a_page_reads_what_is_stored_and_buys_nothing",
                  "test_translations_are_asked_for.py::test_the_reader_s_request_buys_only_what_is_missing_once_and_it_is_kept",
                  "test_translations_are_asked_for.py::test_an_english_original_that_changed_is_out_of_date_until_asked_again",
                  "test_translations_are_asked_for.py::test_preparing_a_resident_s_documents_in_spanish_buys_nothing"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-18",
        "date": "2026-09-29",
        "title": "KD-31: el tamizaje cita como contexto el tratamiento informado como recibido antes",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Junto a una omisión del mismo tipo (antiagregante, adrenalina), el tamizaje cita lo que el residente "
                   "informó como recibido antes de su atención (TD-36): historia, no su orden ni una administración de "
                   "este encuentro, con la fuente, la hora y el minuto que registró el lector; una hora que el lector no "
                   "separó queda en la cita y no se inventa. La definición, el peso y el resultado del evento no cambian; "
                   "la fila dice que la lectura es del docente (faculty_interpretation). Una revisión ya guardada "
                   "conserva el tamizaje con que se guardó."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["rubric_screening"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_prior_treatment_in_screening.py::test_a_reported_prior_treatment_is_quoted_and_the_result_does_not_move",
                  "test_prior_treatment_in_screening.py::test_no_time_is_invented_and_the_written_one_stays_in_the_quote",
                  "test_prior_treatment_in_screening.py::test_a_prior_treatment_of_another_kind_or_a_record_without_any_changes_nothing"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-19",
        "date": "2026-09-29",
        "title": "DC9: las filas TD/F/C de las composiciones son las de su origen, como propuesta pendiente",
        "scope": {"level": "variant", "variants": [
            "hypoglycemia_cfg_alcohol_fasting_failed_moderate", "hypoglycemia_cfg_alcohol_fasting_working_moderate",
            "hypoglycemia_cfg_alcohol_fasting_working_severe", "hypoglycemia_cfg_insulin_failed_moderate",
            "hypoglycemia_cfg_insulin_failed_severe", "hypoglycemia_cfg_insulin_working_moderate",
            "hypoglycemia_cfg_sulfonylurea_failed_moderate", "hypoglycemia_cfg_sulfonylurea_failed_severe",
            "hypoglycemia_cfg_sulfonylurea_working_moderate"]},
        "kind": "policy",
        "reason": ("Cada composición de hipoglicemia recibe las filas TD1, F1, C1 y C3 de su caso de origen como "
                   "propuesta inicial trazable, marcada PENDING FACULTY REVIEW (DC9), con el origen y su revisión. Una "
                   "propuesta no es una declaración: no entra en los objetivos de la composición (su evaluación sigue en "
                   "la transición), la referencia TDFC aprobada no cambia y una composición con propuestas pendientes no "
                   "se ofrece a ningún residente (sólo se abre en el sandbox docente)."),
        "authorised_by": INSTRUCTION_2026_09_29_POST_V3,
        "affects": {"modules": ["tdfc_declarations"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_tdfc_composition_proposals.py::test_every_composition_has_its_origin_s_rows_as_a_pending_proposal",
                  "test_tdfc_composition_proposals.py::test_a_proposal_is_never_a_declaration_and_the_reference_is_untouched",
                  "test_tdfc_composition_proposals.py::test_no_composition_is_exposable_or_reachable_by_a_resident_path"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-20",
        "date": "2026-09-29",
        "title": "DF-23 fila 6 (B): la pared reperfundida queda aturdida; a lo sumo levemente disminuida",
        "scope": {"level": "family", "family": "acs"},
        "kind": "clinical_decision_applied",
        "reason": ("Tras reperfundir, lv_function volvía hasta 0,85, el umbral de «contracts normally», y a las 4-5 h el "
                   "POCUS describía la pared como normal mientras el evento decía «recovers only partly». Decisión B: la "
                   "circulación mejora como en el modelo, pero una pared isquémica y reperfundida queda aturdida durante "
                   "el encuentro y se describe, como máximo, levemente disminuida. Sólo cambian las palabras: lv_function, "
                   "la circulación, las presiones y los tiempos son los mismos (probado con y sin la regla). C14, TDFC y "
                   "los eventos críticos no cambian. Un encuentro empezado antes no tiene la marca y conserva su lectura."),
        "authorised_by": INSTRUCTION_2026_09_29_CLOSING,
        "affects": {"modules": ["acs_reperfusion", "family_engine"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_reperfused_wall_stays_stunned.py::test_the_reperfused_wall_is_at_best_mildly_reduced_and_nothing_else_moves",
                  "test_reperfused_wall_stays_stunned.py::test_a_worse_wall_is_described_as_it_is_and_a_closed_artery_is_untouched",
                  "test_reperfused_wall_stays_stunned.py::test_the_stunned_wall_is_said_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-21",
        "date": "2026-09-29",
        "title": "DF-23 fila 7 (A): anaphylaxis_63m_betablocked muestra fibrilación auricular en el monitor y el ECG",
        "scope": {"level": "variant", "variants": ["anaphylaxis_63m_betablocked"]},
        "kind": "clinical_decision_applied",
        "reason": ("El caso documenta FA (apixabán, el ritmo irregular que describe la esposa, pulso irregular al examen) "
                   "pero el monitor y el ECG decían ritmo sinusal, porque el ritmo se derivaba de la FC. Ahora muestran FA "
                   "con FC 64. El bloqueo beta, la respuesta a la adrenalina y la respuesta al glucagón son las mismas "
                   "(probado contra la etiqueta sinusal). C14, TDFC y los eventos críticos no cambian."),
        "authorised_by": INSTRUCTION_2026_09_29_CLOSING,
        "affects": {"modules": ["clinical_cases"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_betablocked_anaphylaxis_rhythm.py::test_the_monitor_and_the_ecg_show_atrial_fibrillation_at_64",
                  "test_betablocked_anaphylaxis_rhythm.py::test_the_physiology_is_the_one_the_sinus_label_had",
                  "test_cognitive_encounters.py::test_real_patient_variants_execute_their_management_without_af_state"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-22",
        "date": "2026-09-29",
        "title": "DF-23 fila 8 (A modificada): embarazo, FUM y menstruación son un tema propio; sin dato, «No documentado»",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("«¿Cuándo fue su última regla?» caía en la rama genérica de «cuándo» y se respondía con el inicio de los "
                   "síntomas. Las preguntas sobre embarazo, FUM/LMP, última regla o menstruación son ahora un tema propio "
                   "que nunca cae en el inicio: sin dato escrito por el caso se responde «Not documented.» («No "
                   "documentado.»), sin inventar FUM, estado de embarazo, adherencia anticonceptiva ni resultado, y sin "
                   "consultar al proveedor. La revisión de la historia no cuenta esas preguntas como inicio. "
                   "pulmonary_embolism_33f no recibe historia inventada; la prueba de embarazo sigue solicitada y sin "
                   "resultado modelado (TD-22, sin cambio). No se modela la β-hCG."),
        "authorised_by": INSTRUCTION_2026_09_29_CLOSING,
        "affects": {"modules": ["patient_conversation", "history_review", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pregnancy_history_topic.py::test_an_undocumented_pregnancy_question_answers_not_documented_and_never_onset",
                  "test_pregnancy_history_topic.py::test_an_authored_pregnancy_topic_is_said_as_written",
                  "test_pregnancy_history_topic.py::test_the_history_review_never_counts_a_period_question_as_onset",
                  "test_pregnancy_history_topic.py::test_a_pregnancy_test_is_ordered_with_no_result_modelled"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-23",
        "date": "2026-09-29",
        "title": "Hipoglicemia: la vía de llegada se nombra sin decir quién la instaló",
        "scope": {"level": "family", "family": "hypoglycemia"},
        "kind": "text",
        "reason": ("La mayoría de los relatos no tiene paramédicos. La línea de llegada dice ahora «Peripheral IV in place "
                   "in the left forearm.» («Vía venosa periférica instalada en el antebrazo izquierdo.»): lo que importa es "
                   "que existe una vía, no quién la instaló. En la sala en español sigue al relato del caso: español donde "
                   "su traducción está aprobada, inglés donde no. La redacción anterior sigue legible en los registros."),
        "authorised_by": INSTRUCTION_2026_09_29_CLOSING,
        "affects": {"modules": ["glucose_rescue", "language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_arrival_line_is_neutral.py::test_the_arrival_line_names_the_line_and_nobody",
                  "test_arrival_line_is_neutral.py::test_the_line_follows_the_case_narrative_language"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-24",
        "date": "2026-09-29",
        "title": "TD-18 sin I-F18: el encuentro y su directiva en una transacción, errores registrados, claves únicas y filas ilegibles",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Ciclo 10, C10-03. I-F09: crear el encuentro y consumir la directiva docente eran dos transacciones; "
                   "ahora son una, y si la directiva ya no espera no se escribe el encuentro. I-F10: todo error de la base "
                   "se mostraba como «temporarily unavailable» sin dejar rastro; ahora el registro del servidor guarda su "
                   "clase y su lugar, nunca su mensaje. I-F06: los números de secuencia de rúbricas, borradores, fotos "
                   "mostradas y el libro de presupuesto de imágenes tienen índice único. I-F19: una observación vigente "
                   "duplicada por una versión anterior ya no deja la base de progreso inaccesible: se abre sin ese índice y "
                   "check_database.py --integrity lista la repetición. I-F20: una columna JSON corrupta se lee fila por "
                   "fila y la fila lo dice. I-F18 sigue fuera (DF-24)."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE10,
        "affects": {"modules": ["account_store", "encounter_directives", "curriculum_runtime", "store_integrity",
                                "rubric_store", "progress_store", "image_bank", "progress_portal", "check_database"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_store_integrity.py::test_the_launch_writes_the_encounter_and_uses_the_directive_together",
                  "test_store_integrity.py::test_a_directive_no_longer_waiting_writes_no_encounter",
                  "test_store_integrity.py::test_a_failure_is_logged_by_class_and_place_never_by_its_message",
                  "test_store_integrity.py::test_every_unique_key_is_an_index_of_a_new_database",
                  "test_store_integrity.py::test_an_old_repeat_no_longer_locks_the_store_and_is_reported",
                  "test_store_integrity.py::test_a_corrupt_column_is_said_on_its_row_and_the_page_still_reads"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-25",
        "date": "2026-09-29",
        "title": "TD-44: activar, desactivar o cambiar el rol o el año de una cuenta queda con su autor y su hora",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Ciclo 10, C10-04: el paso 1 de la Fase 2 de roles, en el orden que registró el docente. Cada cambio "
                   "de estado, rol o año se escribe en mrs_account_changes, en la misma transacción que el cambio, con "
                   "quién lo hizo y cuándo; guardar sin cambiar nada no escribe nada. Sólo un administrador lo lee, en "
                   "«Account change history». La tabla es nueva y sólo se agrega: una base anterior la crea al abrir. "
                   "El índice de un único encuentro activo por residente pasa por store_integrity, como los demás. "
                   "Al cerrar el ciclo (C10-11), la suite completa listó una vez dos cambios del mismo segundo al "
                   "revés: el id de cada cambio empieza ahora por el nanosegundo, y el orden no depende del azar."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE10,
        "affects": {"modules": ["account_store", "account_portal", "store_integrity", "report_language"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_account_changes_are_audited.py::test_deactivating_and_reactivating_is_written_with_its_author_and_time",
                  "test_account_changes_are_audited.py::test_changes_within_one_second_still_list_newest_first",
                  "test_account_changes_are_audited.py::test_role_and_year_changes_are_written_and_a_save_without_change_is_not",
                  "test_account_changes_are_audited.py::test_only_an_administrator_reads_the_history",
                  "test_account_changes_are_audited.py::test_the_administrator_sees_the_history_and_the_resident_page_never_shows_it"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-26",
        "date": "2026-09-29",
        "title": ("TD-42, TD-43 y TD-38: las pantallas del piloto distinguen encuentros parecidos, no ofrecen un ZIP "
                  "vencido y no preguntan después de un plan"),
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Ciclo 10, C10-07. TD-42: el selector «Encounter record» del docente numera («· #n», por hora de "
                   "actualización e id) los encuentros que se leen igual. TD-43: un ZIP del portafolio ya preparado "
                   "deja de ofrecerse cuando cambia lo que el portafolio contiene, y cada documento en caché lleva la "
                   "revisión confirmada; la clave duplicada «Working model» sale del catálogo de pantallas y una "
                   "prueba impide otra; el radar de las tarjetas se dibuja a lo más a su propio ancho (a 240 px sus "
                   "rótulos se leían a 6,5–7,7 px); la columna «Through» queda de ancho medio; la evidencia por marco "
                   "se abre bajo la ficha del residente y no al final de la página. TD-38: un envío que sólo trae "
                   "planes (condicional, repetición, indicación al paciente o tratamiento previo) se dice como "
                   "registrado y el Trace lo guarda como no ejecutado, sin la pregunta genérica y sin minutos. El "
                   "lector no cambia: reconoce lo mismo. Los encuentros guardados quedan como están."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE10,
        "affects": {"modules": ["curriculum_runtime", "portfolio", "report_language", "faculty_cohort",
                                "evidence_views", "unexecuted_items", "app"],
                    "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_pilot_screens_cycle10.py::test_two_encounters_of_the_same_minute_read_apart_in_the_faculty_selector",
                  "test_pilot_screens_cycle10.py::test_a_prepared_zip_is_dropped_when_another_document_is_confirmed",
                  "test_pilot_screens_cycle10.py::test_a_card_draws_its_radar_at_its_own_width_so_the_labels_keep_their_size",
                  "test_pilot_screens_cycle10.py::test_the_through_column_keeps_a_medium_width",
                  "test_pilot_screens_cycle10.py::test_the_resident_s_evidence_opens_under_their_header_not_after_every_record",
                  "test_screen_catalog_has_no_duplicate_keys.py::test_no_catalog_dictionary_repeats_a_key",
                  "test_plans_alone_are_recorded.py::test_a_plan_alone_is_said_as_recorded_and_nothing_asks_after_it",
                  "test_plans_alone_are_recorded.py::test_an_order_to_run_now_beside_a_plan_is_still_read_and_run",
                  "test_plans_alone_are_recorded.py::test_only_plans_are_told_apart_from_everything_else"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-27",
        "date": "2026-09-29",
        "title": ("DC4-F (opción B mínima): el glucagón y el octreótido por la cánula fallida actúan como una dosis "
                  "subcutánea"),
        "scope": {"level": "family", "family": "hypoglycemia"},
        "kind": "clinical_decision_applied",
        "reason": ("Ciclo 10, C10-09. Lo que el glucagón o el octreótido dejan en el tejido por la cánula que no está en "
                   "la vena se absorbe desde ahí como una dosis subcutánea, una vía válida de ambos; la dosis actúa como "
                   "la misma dosis dada por vía subcutánea. En este motor el inicio y el efecto de ambos no dependen de "
                   "la vía, así que ninguna trayectoria cambia: lo que cambia es el registro técnico, que decía «as "
                   "modelled; pending faculty decision (DC4-F)» y ahora dice «absorbed from the tissue as a "
                   "subcutaneous dose (DC4-F)»; por una vía que funciona dice «as modelled». La fracción registrada "
                   "como llegada directa a la circulación sigue siendo el 15 %. Sólo encuentros nuevos: los registros "
                   "guardados conservan su texto."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE10,
        "affects": {"modules": ["glucose_rescue", "family_engine", "hypoglycemia_battery", "hypoglycemia_catalog"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_dc4f_failed_line_as_subcutaneous.py::test_six_configurations_run_through_a_failed_line",
                  "test_dc4f_failed_line_as_subcutaneous.py::"
                  "test_a_dose_through_the_failed_line_acts_as_the_same_dose_given_subcutaneously",
                  "test_dc4f_failed_line_as_subcutaneous.py::test_through_a_working_line_the_record_says_as_modelled",
                  "test_hypoglycemia_lines.py::test_glucagon_through_the_failed_line_keeps_its_modelled_effect_and_says_why"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-29-28",
        "date": "2026-09-29",
        "title": ("TD-10, TD-03, TD-09 y TD-05: el commit en cada turno del Trace, los vínculos de marco congelados con "
                  "la observación, la cola docente más rápida y las pruebas de recarga aisladas"),
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Ciclo 10, C10-10. TD-10: cada turno del Management Trace, decisión o actividad, guarda el commit "
                   "del código que lo atendió (code_version), además del que inició el encuentro. TD-03: una "
                   "observación nueva guarda los vínculos de marco que su objetivo tenía al confirmarse, y la "
                   "evidencia por marco la cuenta bajo esos; una registrada antes sigue leyendo los de hoy. TD-09: la "
                   "cola docente resuelve todos los objetivos de un encuentro con una sola lectura de su base "
                   "congelada (de 2,9 a 0,3 ms por encuentro). TD-05: ya no aplicaba; cada prueba que muta módulos "
                   "corre en un intérprete aparte, y una prueba estática lo mantiene. Nada cambia en lo que le pasa "
                   "al paciente ni en cómo se juzga un encuentro."),
        "authorised_by": INSTRUCTION_2026_09_29_CYCLE10,
        "affects": {"modules": ["app", "progress_store", "evidence_views"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_trace_turns_carry_the_code.py::test_an_order_and_an_examination_each_carry_the_code_that_answered_them",
                  "test_framework_links_are_frozen.py::test_a_code_the_mapping_dropped_still_holds_the_observation_confirmed_under_it",
                  "test_framework_links_are_frozen.py::test_an_observation_recorded_before_the_links_were_frozen_reads_todays_links",
                  "test_framework_links_are_frozen.py::test_an_observation_confirmed_with_no_link_to_the_framework_counts_under_none",
                  "test_framework_links_are_frozen.py::test_an_observation_recorded_today_carries_its_objectives_links",
                  "test_faculty_queue_reads_the_basis_once.py::test_the_faculty_queue_reads_each_encounters_basis_once",
                  "test_reload_tests_run_isolated.py::test_the_reload_tests_touch_modules_only_in_their_own_interpreter",
                  "test_reload_tests_run_isolated.py::test_the_check_would_have_caught_a_mutation_in_the_file_itself"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-01",
        "date": "2026-09-30",
        "title": ("DC6 (P-01 A): la tiamina es una medida complementaria de D3; su omisión aislada no baja D3 de 2 y "
                  "darla puede contribuir a D3 = 3"),
        "scope": {"level": "family", "family": "hypoglycemia",
                  "applies_to": "configuraciones con déficit de tiamina; en el banco, hypoglycemia_54m_thiamine"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente P-01 A (DC6). Desde la cobertura 1.1 la tiamina era un segundo objetivo de D3 "
                   "sin peso definido. Ahora la declaración de D3 lo dice: es una medida complementaria; si la "
                   "corrección de la glucosa, que va primero, fue adecuada, su omisión aislada no baja D3 de 2 y "
                   "nunca justifica demorar la glucosa; dada apropiadamente, puede contribuir a D3 = 3 cuando el "
                   "resto del manejo también lo justifica. Reconoce la tiamina sin penalizar la prioridad correcta "
                   "de la glucosa. Sólo encuentros nuevos: cada encuentro se juzga con la declaración congelada al "
                   "iniciarlo, y ninguna evaluación confirmada se relee (P-02 A)."),
        "authorised_by": INSTRUCTION_2026_09_30_PACKET10,
        "affects": {"modules": ["hypoglycemia_catalog"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_dc6_thiamine_complementary.py::"
                  "test_thiamine_is_a_complementary_measure_of_d3_wherever_the_deficit_is_declared",
                  "test_dc6_thiamine_complementary.py::"
                  "test_an_encounter_launched_before_the_change_keeps_the_wording_it_was_launched_with",
                  "test_hypoglycemia_catalog.py::test_thiamine_is_a_second_objective_and_not_a_critical_event"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-02",
        "date": "2026-09-30",
        "title": ("P-06: las declaraciones del TEP dicen el criterio de trombólisis que aplica el motor (shock "
                  "obstructivo atribuible al TEP, o hipotensión sostenida de 15 minutos consecutivos)"),
        "scope": {"level": "family", "family": "pulmonary_embolism",
                  "applies_to": ("pulmonary_embolism_33f (D3 y pe_unindicated_thrombolysis) y "
                                 "pulmonary_embolism_61m (D3 y la fila C1 de TDFC)")},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente P-06 B. Las declaraciones decían sólo «sustained hypotension», mientras el "
                   "motor indica la lisis también por un shock obstructivo atribuible al TEP desde la llegada. La "
                   "redacción nueva, «obstructive shock attributable to the PE, or sustained hypotension (SBP < 90 "
                   "mmHg for 15 consecutive minutes)» (en español: «shock obstructivo atribuible al TEP, o "
                   "hipotensión sostenida (PAS < 90 mmHg durante 15 minutos consecutivos)»), va en D3 y el evento "
                   "crítico de la 33f, en D3 de la 61m y en su fila C1 de TDFC. El motor, sus notas y el tamizaje no "
                   "cambian: el tamizaje de los encuentros anteriores al 2026-09-29 lee esas notas. Sólo encuentros "
                   "nuevos: la declaración y TDFC se congelan con cada encuentro, y la referencia TDFC aprobada de "
                   "los anteriores no cambia."),
        "authorised_by": INSTRUCTION_2026_09_30_PACKET10,
        "affects": {"modules": ["case_assessment_bank", "tdfc_declarations"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_lysis_criterion_wording.py::"
                  "test_every_mention_of_sustained_hypotension_carries_the_obstructive_shock_beside_it",
                  "test_pe_lysis_criterion_wording.py::test_the_criterion_is_stated_in_d3_the_event_and_c1",
                  "test_pe_lysis_criterion_wording.py::test_an_encounter_frozen_before_keeps_its_approved_tdfc_wording",
                  "test_pe_lysis_criterion_wording.py::test_the_engine_and_the_notes_the_screening_reads_are_unchanged",
                  "test_evaluation_basis.py::test_the_legacy_snapshot_is_the_code_before_the_change_for_every_other_case"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-03",
        "date": "2026-09-30",
        "title": "P-10: el portafolio completo de una cuenta inactiva lo prepara sólo un administrador",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Decisión docente P-10 A como regla técnica de permisos. Con la cuenta del residente inactiva, "
                   "el portafolio completo (el ZIP para entregar al exusuario) lo prepara y descarga sólo un "
                   "administrador; la función lo exige con el rol que el store lee del token, y la página del "
                   "docente dice quién lo prepara en lugar del botón. El docente sigue inspeccionando el registro "
                   "histórico y los documentos de cada encuentro con sus permisos normales; nada se borra ni "
                   "cambia. El portafolio de una cuenta activa sigue igual para todos."),
        "authorised_by": INSTRUCTION_2026_09_30_PACKET10,
        "affects": {"modules": ["portfolio", "report_language"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_inactive_account_portfolio_export.py::"
                  "test_only_the_administrator_prepares_an_inactive_account_s_complete_portfolio",
                  "test_inactive_account_portfolio_export.py::test_an_active_resident_s_portfolio_is_prepared_as_before",
                  "test_inactive_account_portfolio_export.py::"
                  "test_the_faculty_page_says_who_prepares_it_and_the_administrator_s_page_offers_it"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-04",
        "date": "2026-09-30",
        "title": "P-11: los 10 scripts de regresión heredados quedan retirados con su motivo; cada script, activo o retirado",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Decisión docente P-11 B sobre el diagnóstico C10-01. Los 10 scripts que fallan en código o "
                   "textos que ya no existen quedan en RETIRED_REGRESSIONS de run_regressions.py, cada uno con su "
                   "motivo, y se conservan; ninguno se corre. Una prueba exige que cada regression_*.py esté activo o "
                   "retirado y nunca ambos. El ejecutor informa «56/56 activas; 10 retiradas», no «56 de 66». Nada "
                   "cambia en la aplicación."),
        "authorised_by": INSTRUCTION_2026_09_30_PACKET10,
        "affects": {"modules": ["run_regressions"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_regression_scripts_are_active_or_retired.py::test_every_script_is_active_or_retired_and_never_both",
                  "test_regression_scripts_are_active_or_retired.py::test_every_retired_script_says_why_and_is_kept",
                  "test_regression_scripts_are_active_or_retired.py::test_the_runner_reports_active_and_retired_apart"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-05",
        "date": "2026-09-30",
        "title": "TD-46: una línea del POCUS o del E-FAST de un caso sin relato aprobado se ve entera en inglés",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("TD-46 aprobado por el docente. Antes de que el docente aprobara el relato de un caso, "
                   "language.say traducía palabras sueltas dentro de su POCUS y la línea quedaba mezclada («Moderately "
                   "reducido global contraction»). Ahora, con el caso conocido (la sala y cada documento lo nombran), "
                   "cada línea que todavía dice un hallazgo del POCUS o del E-FAST escrito por el caso se aparta "
                   "entera, con su rótulo, antes de las reglas, y se muestra en inglés; en la forma compacta del "
                   "Trace, cada sección. Un caso aprobado lee su línea entera en español, y los hallazgos que compone "
                   "el motor se dicen como antes. Sin traducciones nuevas ni llamadas."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_pocus_line_whole_until_approved.py::"
                  "test_the_case_s_own_line_stays_whole_in_english_until_its_case_is_approved",
                  "test_pocus_line_whole_until_approved.py::test_an_approved_case_reads_the_whole_line_in_spanish",
                  "test_pocus_line_whole_until_approved.py::test_the_findings_the_engine_composes_are_said_as_before",
                  "test_pocus_line_whole_until_approved.py::test_no_bank_case_leaves_a_line_in_two_languages"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-06",
        "date": "2026-09-30",
        "title": "P-04: la trombólisis actúa sobre el trombo esté o no indicada; efecto, sangrado y juicio, separados",
        "scope": {"level": "family", "family": "pulmonary_embolism",
                  "applies_to": "pulmonary_embolism_33f y 61m, y el núcleo que comparten los casos generados de TEP"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente P-04 B con condiciones. pe_obstruction.lysis_effect ya no exige la indicación: "
                   "cualquier primera dosis disuelve la parte embólica de la obstrucción con la misma curva docente, "
                   "y lo que eso cambia en el paciente depende de todo lo demás que actúa sobre él. El sangrado sigue "
                   "con los mecanismos existentes (la pérdida oculta y, donde el caso declara un motivo para sangrar, "
                   "ese sangrado), sin tasas de PEITHO. Las notas de la sala ya no prometen mejoría («lo que cambie se "
                   "ve al reevaluar»), y la del sangrado de la 33f ya no afirma que la presión cae con él. La "
                   "indicación se sigue juzgando con el registro del minuto de la dosis, y el tamizaje dice que lo "
                   "que siguió no lo cambia. Las notas antiguas conservan su traducción para los registros previos. "
                   "Sólo encuentros nuevos."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["pe_obstruction", "rubric_screening", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_obstruction.py::test_a_normotensive_submassive_embolism_has_no_indication",
                  "test_pe_obstruction.py::"
                  "test_an_unindicated_thrombolytic_still_reperfuses_and_is_still_judged_on_its_minute",
                  "test_pe_obstruction.py::test_a_patient_with_a_reason_to_bleed_bleeds_badly",
                  "test_generated_pe.py::test_thrombolysis_before_the_indication_acts_and_stays_unindicated"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-07",
        "date": "2026-09-30",
        "title": ("P-05: el resto de un esquema de alteplasa completa la primera dosis; otra dosis es un segundo "
                  "curso registrado, sin efecto propio"),
        "scope": {"level": "family", "family": "pulmonary_embolism"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente P-05 D, como simplificación explícita. Cada dosis lleva en su registro de "
                   "indicación (versión 3) el agente, la dosis y el curso: la inicial, el resto de un esquema de "
                   "alteplasa (hasta 100 mg dentro de 120 minutos de la primera) o un segundo curso, con su "
                   "exposición adicional. El segundo curso no agrega reperfusión ni un sangrado con magnitud propia, "
                   "y la sala dice que es una simplificación, no evidencia de que repetir no tenga efecto. La "
                   "evolución pendiente de la primera dosis sigue: nunca se reinicia ni desaparece. Además, cada "
                   "dosis se lista una sola vez entre los medicamentos dados: la rama del TEP la escribía dos veces."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["pe_obstruction", "family_engine", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_obstruction.py::test_a_persisting_shock_does_not_make_a_second_dose_indicated",
                  "test_pe_obstruction.py::test_the_rest_of_an_alteplase_regimen_completes_the_first_dose",
                  "test_pe_obstruction.py::"
                  "test_a_second_course_neither_restarts_nor_stops_the_first_and_adds_no_effect"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-08",
        "date": "2026-09-30",
        "title": ("P-06 corregido: el criterio de lisis distingue el shock obstructivo de la hipotensión sostenida, "
                  "con el vasopresor que la presión necesita"),
        "scope": {"level": "family", "family": "pulmonary_embolism",
                  "applies_to": ("D3 y pe_unindicated_thrombolysis de la 33f; D3, su alternativa y la fila C1 de "
                                 "TDFC de la 61m; las explicaciones del tamizaje")},
        "kind": "clinical_decision_applied",
        "reason": ("Corrección docente de P-06 el mismo día. El texto dice ahora la regla que aplica el motor: shock "
                   "obstructivo atribuible al TEP (PAS < 90 mmHg, o un vasopresor necesario para alcanzar 90 mmHg "
                   "pese a un llenado adecuado, con signos de hipoperfusión), reconocido desde que está presente, u "
                   "hipotensión sostenida (PAS < 90 mmHg, o un vasopresor necesario para mantenerla en 90 mmHg o "
                   "más, durante 15 minutos consecutivos); un vasopresor que la presión no necesita, o una presión "
                   "bajada por sangrado o un fármaco, no es ninguno. El texto vive junto a la regla "
                   "(pe_obstruction.CRITERION_TEXT). El motor no modela un estado de llenado aparte: «pese a un "
                   "llenado adecuado» es la presión que explica la embolia, sin sangrado ni caídas por fármacos. La "
                   "redacción de C-2026-09-30-02 y la anterior quedan en los encuentros que se congelaron con ellas."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["pe_obstruction", "case_assessment_bank", "tdfc_declarations", "rubric_screening"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_lysis_criterion_wording.py::test_the_criterion_is_stated_in_d3_the_event_and_c1",
                  "test_pe_lysis_criterion_wording.py::test_the_engine_applies_the_rule_the_declarations_state",
                  "test_pe_lysis_criterion_wording.py::test_an_encounter_frozen_before_keeps_its_approved_tdfc_wording",
                  "test_evaluation_basis.py::test_the_legacy_snapshot_is_the_code_before_the_change_for_every_other_case"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-09",
        "date": "2026-09-30",
        "title": "P-07: pulmonary_edema_75f llega con la vista neutral; la aprobación clínica de V34 queda pendiente",
        "scope": {"level": "variant", "variants": ["pulmonary_edema_75f"]},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente P-07. El paquete de imágenes agrega, bajo la cuenta del docente, una revisión "
                   "clínica «pending» de V34 para su estado de llegada, después de las aprobaciones que tenía; con "
                   "las dos revisiones exigidas (configuración del piloto) la sala muestra la vista neutral y el "
                   "examen escrito. V34 no se borra ni se excluye, el estado clínico del caso no cambia y no se genera "
                   "ninguna imagen: V34 sigue siendo utilizable, así que nada pide una nueva."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["assets/patient_images/approvals.json"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_p07_75f_arrives_with_the_neutral_view.py::"
                  "test_the_pack_keeps_what_was_approved_and_adds_the_pending_decision_last",
                  "test_p07_75f_arrives_with_the_neutral_view.py::"
                  "test_after_the_import_v34_is_usable_but_not_approved_so_the_pilot_shows_the_neutral_view"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-10",
        "date": "2026-09-30",
        "title": "TD-47: con el tubo endotraqueal no se ausculta ni se cobra estridor; la anafilaxia sigue su curso",
        "scope": {"level": "family", "family": "anaphylaxis"},
        "kind": "technical_defect",
        "reason": ("TD-47, con la decisión R-3. El estridor dependía sólo de la reacción y seguía marcado, restando "
                   "SpO2 y fijando el esfuerzo, en una paciente intubada. Ahora el estridor se oye y se cobra sólo sin "
                   "tubo (anaphylaxis_reaction.stridor_heard), y el examen de una paciente intubada dice «no stridor "
                   "through the tube» con las sibilancias que escribió el caso. La reacción, el broncoespasmo y la "
                   "circulación no cambian, y no se modela una vía aérea difícil: intubar sigue resultando siempre."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["anaphylaxis_reaction", "family_engine"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_td47_and_r4_engine_findings.py::test_no_stridor_is_heard_or_charged_through_the_tube",
                  "test_td47_and_r4_engine_findings.py::test_without_a_tube_the_stridor_and_its_price_are_as_before",
                  "test_td47_and_r4_engine_findings.py::test_the_intubated_chest_keeps_each_case_s_own_wheeze"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-11",
        "date": "2026-09-30",
        "title": "R-3: C3 de anaphylaxis_29f es una oportunidad parcial: la anticipación de la vía aérea, no su ejecución",
        "scope": {"level": "variant", "variants": ["anaphylaxis_29f"]},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente R-3 sobre T-1. La fila C3 de TDFC de la 29f observa el reconocimiento de la "
                   "amenaza, la anticipación de una vía aérea difícil (pedir ayuda capaz de manejarla o prepararla) "
                   "y la reevaluación del estridor; ya no incluye el oxígeno, que observa F1. Lo que queda fuera dice "
                   "que la ejecución no se observa, porque intubar siempre resulta, y la regla de confirmación es la "
                   "del docente: nunca por la adrenalina y el oxígeno solos. TDFC no tiene un nivel parcial por "
                   "observación: la fila lo dice en su componente, su evidencia y lo que queda fuera, con la revisión "
                   "R-3 junto a su revisión original. Sólo encuentros nuevos."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["tdfc_declarations", "tdfc_review"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_tdfc_opportunities.py::test_the_published_final_table_is_the_bank_s",
                  "test_r2_r3_declarations.py::test_the_29f_c3_row_observes_the_anticipation_and_says_what_it_cannot"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-12",
        "date": "2026-09-30",
        "title": "R-2: criterios C14 de acs_61m_posterior y acs_70f_left_main; sus fichas siguen pendientes",
        "scope": {"level": "variant", "variants": ["acs_61m_posterior", "acs_70f_left_main"]},
        "kind": "clinical_decision_applied",
        "reason": ("Decisión docente R-2 para los dos casos discutidos; aprueba los criterios, no las fichas. 61m: "
                   "no se exige reconocer la hipocinesia posterior sutil, que el informe escrito entrega, sino usar la "
                   "motilidad informada con el ECG y las derivaciones posteriores; una aorta no dilatada en el POCUS "
                   "no descarta una disección. 70f: ante hallazgos intermedios no hay una respuesta obligatoria; un "
                   "bolo pequeño con su límite y reevaluación se juzga en contexto y por la adaptación posterior. Los "
                   "borradores en español de C14 y la hoja R-2 lo reflejan; las otras 12 fichas siguen pendientes, "
                   "sin marcas ni firmas. Sólo encuentros nuevos."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["case_assessment_bank", "c14_review", "spanish_drafts", "pocus_review_notes",
                                "tools_review_sheets"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_r2_r3_declarations.py::test_the_61m_c14_row_does_not_require_the_subtle_finding",
                  "test_r2_r3_declarations.py::test_the_70f_c14_row_accepts_a_justified_small_bolus",
                  "test_c14_opportunities.py::test_the_final_table_document_is_the_bank_s_declarations",
                  "test_spanish_drafts.py::test_every_c14_text_of_the_bank_has_one_draft_and_no_draft_is_stale"],
        "preservation": None,
    },
    {
        "id": "C-2026-09-30-13",
        "date": "2026-09-30",
        "title": ("R-4: las 18 frases finales del motor quedan para revisión, y la sala usa «aumento de volumen», "
                  "«dolor a la palpación» y «suero glucosado»"),
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("Decisión docente R-4. Los borradores de las 18 frases toman su versión final (la reposición de "
                   "volumen de la fila 1, «reaparece» y «hemitórax», la frecuencia de la fila 9 como la de la "
                   "ventilación asistida, que es la que muestra el motor, y la terminología acordada) y se entregan "
                   "juntos para su revisión; ninguno se aprueba ni se muestra. La fila 3 conserva «menor esfuerzo»: "
                   "una prueba verifica que el motor nunca la escribe junto al agotamiento. Las frases de la sala que "
                   "ya tenían español usan la misma terminología («aumento de volumen», «dolor a la palpación», «suero "
                   "glucosado»)."),
        "authorised_by": INSTRUCTION_2026_09_30_SECOND,
        "affects": {"modules": ["spanish_drafts", "language", "tools_review_sheets"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_spanish_drafts.py::test_every_engine_sentence_has_its_review_reading_and_nothing_else_does",
                  "test_td47_and_r4_engine_findings.py::test_reduced_effort_is_never_written_beside_exhaustion",
                  "test_review_sheets_are_current.py::test_the_sheets_on_disk_are_the_ones_the_code_writes"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-01",
        "date": "2026-10-02",
        "title": "El portal docente en español muestra en español el tipo de cada evento crítico y sus decisiones",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Error de presentación determinista hallado en la revisión prepiloto: el tipo de evento («Critical "
                   "omission», «Dangerous action») y las opciones de la decisión («Not decided yet», «Confirmed - "
                   "applies the penalty», «Dismissed - no penalty») se mostraban en inglés en el portal en español, "
                   "aunque el catálogo revisado ya tenía su traducción. Ahora pasan por ese catálogo, como el resto "
                   "de la pantalla. No cambia qué se guarda, ni la penalización, ni ninguna regla."),
        "authorised_by": INSTRUCTION_PREPILOT_REVIEW,
        "affects": {"modules": ["rubric_portal"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_rubric_portal.py::test_a_spanish_reader_decides_each_event_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-02",
        "date": "2026-10-02",
        "title": "TD-48: el E-FAST muestra cada ventana que documenta su caso, en la sala, el Trace y los documentos",
        "scope": {"level": "family", "family": "trauma"},
        "kind": "technical_defect",
        "reason": ("D-1. La sala, el Management Trace y los documentos de revisión mostraban del E-FAST sólo "
                   "«Pericardium: No pericardial fluid»: el hemotórax izquierdo de la 41m y las ventanas negativas de "
                   "los dos casos de trauma nunca llegaban al residente, y ninguna oportunidad C14 de trauma podía "
                   "observarse. Ahora el informe sigue el protocolo de cinco ventanas (efast_report.SECTIONS), con "
                   "«Not documented» para una ventana que el caso no documenta, sin inventar hallazgos. Un resultado "
                   "anterior no lleva la marca y conserva la línea que su sala mostró. Los títulos y rótulos se dicen "
                   "en español; las líneas del caso, enteras en inglés hasta aprobar su relato (TD-46)."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["efast_report", "family_engine", "family_reports", "app", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_td48_efast_window_by_window.py::test_the_41m_haemothorax_is_in_the_report_with_every_window",
                  "test_td48_efast_window_by_window.py::test_both_trauma_c14_opportunities_can_now_be_observed",
                  "test_td48_efast_window_by_window.py::test_a_window_the_case_does_not_document_says_so",
                  "test_td48_efast_window_by_window.py::test_an_older_record_keeps_the_line_its_room_showed",
                  "test_td48_efast_window_by_window.py::test_the_trace_state_carries_every_window",
                  "test_td48_efast_window_by_window.py::test_spanish_titles_and_whole_lines_until_the_case_is_approved",
                  "test_td48_efast_window_by_window.py::test_with_an_approved_translation_the_report_reads_in_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-03",
        "date": "2026-10-02",
        "title": "TD-49: la trombólisis de un SCA queda registrada una vez por dosis",
        "scope": {"level": "family", "family": "acs"},
        "kind": "technical_defect",
        "reason": ("D-9. La rama de trombólisis del SCA agregaba la dosis a los medicamentos administrados y el "
                   "registro común la agregaba otra vez: el Trace y los documentos mostraban dos administraciones de "
                   "una sola dosis. Ahora queda una fila por dosis, con lo que se dio; una segunda indicación agrega "
                   "una fila más. Es la misma información, presentada sin duplicar: no agrega contenido clínico ni "
                   "cambia la reperfusión."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["family_engine"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_td49_acs_thrombolysis_recorded_once.py::test_each_dose_is_one_row_with_what_was_given",
                  "test_td49_acs_thrombolysis_recorded_once.py::test_the_reperfusion_is_unchanged"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-04",
        "date": "2026-10-02",
        "title": "TD-50: el examen de la anafilaxia dice el estridor que el motor tiene ahora",
        "scope": {"level": "family", "family": "anaphylaxis"},
        "kind": "clinical_decision_applied",
        "reason": ("D-2. El examen de la 29f seguía diciendo «audible inspiratory stridor» después de que el motor "
                   "lo había resuelto con adrenalina. Ahora el examen sigue la bandera de estridor del motor (la "
                   "reacción sobre su umbral, nunca a través de un tubo), no la saturación; tras una intubación "
                   "exitosa se oye el tubo y la reacción sigue. El estridor con que el paciente llegó ya está en sus "
                   "números de llegada y no se cobra otra vez en el minuto 1: sólo cuesta el que aparece y devuelve "
                   "el que se va. La 63m declara que no tiene compromiso de la vía aérea alta y no paga un estridor "
                   "que no se oye."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["anaphylaxis_reaction", "family_engine", "clinical_cases"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_td50_anaphylaxis_stridor_now.py::test_the_written_stridor_goes_when_the_reaction_falls_below_it",
                  "test_td50_anaphylaxis_stridor_now.py::test_a_normal_saturation_does_not_settle_the_stridor",
                  "test_td50_anaphylaxis_stridor_now.py::test_after_a_successful_intubation_the_tube_is_heard_and_the_reaction_goes_on",
                  "test_td50_anaphylaxis_stridor_now.py::test_the_stridor_the_patient_arrived_with_is_not_charged_twice",
                  "test_td50_anaphylaxis_stridor_now.py::test_a_stridor_that_appears_costs_and_one_that_goes_returns",
                  "test_td50_anaphylaxis_stridor_now.py::test_the_63m_has_no_upper_airway_and_pays_for_none",
                  "test_td50_anaphylaxis_stridor_now.py::test_a_case_that_never_heard_a_stridor_keeps_its_words"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-05",
        "date": "2026-10-02",
        "title": "D-4 y D-5: las notas de la trombólisis de la TEP nombran el criterio completo, también en español",
        "scope": {"level": "family", "family": "pulmonary_embolism"},
        "kind": "text",
        "reason": ("D-4: la nota decía «shock obstructivo» sin su criterio. Ahora nombra la sistólica bajo 90 mmHg o "
                   "el vasopresor necesario para llegar a 90, con signos de hipoperfusión, y dice que en shock está "
                   "indicada desde que el shock existe: los 15 minutos consecutivos son sólo de la hipotensión sin "
                   "esos signos, como la regla del motor (pe_obstruction.basis). D-5: en español, «administrada», "
                   "«Trombólisis» con tilde, el fármaco en español y la nota del sangrado, que no tenía traducción."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["pe_obstruction", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_pe_notes_and_row_18.py::test_shock_is_named_whole_and_never_waits_fifteen_minutes",
                  "test_pe_notes_and_row_18.py::test_a_hypotension_without_signs_needs_its_fifteen_minutes",
                  "test_pe_notes_and_row_18.py::test_the_notes_in_spanish_say_administrada_and_the_whole_criterion",
                  "test_pe_notes_and_row_18.py::test_the_regimen_and_the_second_course_name_the_drug_in_spanish",
                  "test_pe_notes_and_row_18.py::test_the_bleeding_note_has_its_spanish",
                  "test_pe_notes_and_row_18.py::test_the_room_never_writes_trombolisis_without_its_accent"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-06",
        "date": "2026-10-02",
        "title": "D-6: la frase 18 de R-4 recupera su verbo, en la sala y en el borrador",
        "scope": {"level": "family", "family": "hypoglycemia"},
        "kind": "text",
        "reason": ("D-6. «Suero glucosado al {n} % a {n} mL/h…» había perdido el verbo que dice que la infusión "
                   "está pasando. Vuelve «El suero glucosado al {n} % pasa a {n} mL/h por la cánula del antebrazo "
                   "izquierdo.», sin cambiar dosis, concentración, vía ni velocidad."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["language", "spanish_drafts"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_pe_notes_and_row_18.py::test_row_18_keeps_its_verb_in_the_room_and_in_the_draft"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-07",
        "date": "2026-10-02",
        "title": "D-7 y D-8: la C14 de la 52m usa la motilidad informada y la de la 70f se juzga con lo que la sala muestra",
        "scope": {"level": "variant", "family": "acs", "variants": ["acs_52m_de_winter", "acs_70f_left_main"]},
        "kind": "clinical_decision_applied",
        "reason": ("D-7: la 52m usa la motilidad que entrega el informe escrito, no exige reconocerla, y activar la "
                   "reperfusión sólo por el ECG es correcto. D-8: en la 70f la sobrecarga sólo se ve en una presión "
                   "que deja de responder y en el mensaje de la sala; no se exige detectarla por examen ni por POCUS, "
                   "un bolo pequeño justificado y reevaluado es aceptable, y lo que el simulador no muestra no es "
                   "evaluable en vez de faltar. Valen desde el encuentro siguiente; las fichas R-2 registran la "
                   "aceptación de los criterios y siguen sin firma."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["case_assessment_bank", "pocus_review_notes", "spanish_drafts", "tools_review_sheets"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_r2_r3_declarations.py::test_the_70f_c14_row_accepts_a_justified_small_bolus",
                  "test_c14_opportunities.py::test_the_final_table_document_is_the_bank_s_declarations",
                  "test_spanish_drafts.py::test_every_c14_text_of_the_bank_has_one_draft_and_no_draft_is_stale",
                  "test_review_sheets_are_current.py::test_the_sheets_on_disk_are_the_ones_the_code_writes"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-08",
        "date": "2026-10-02",
        "title": "D-3 y D-8: lo que el simulador no muestra ni trata se declara por caso y se lee donde el docente evalúa",
        "scope": {"level": "variant", "variants": ["pulmonary_embolism_33f", "acs_70f_left_main", "pneumonia_46f",
                                                   "pneumonia_83m", "trauma_limb_hemorrhage_27m",
                                                   "trauma_hemothorax_41m"]},
        "kind": "clinical_decision_applied",
        "reason": ("D-3: el sangrado de la 33f no se detiene, la alteplasa no se suspende y el ácido tranexámico y el "
                   "crioprecipitado no tienen efecto modelado; esa respuesta no se evalúa, nunca se usa para juzgar "
                   "el rescate hemorrágico y una medida escrita para ella nunca es una omisión. D-8 y TD-53: la "
                   "sobrecarga de la 70f. TD-54: el pulmón y la VCI del POCUS de control, y el E-FAST de control. "
                   "Cada límite se agrega a la declaración del caso, se congela con cada encuentro nuevo y se muestra "
                   "en la rúbrica y en los objetivos con «Nunca las cuente contra el residente». No se excluye ningún "
                   "caso: el objetivo central de cada uno sigue siendo evaluable."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["case_assessment_bank", "encounter_limits", "rubric_portal", "progress_portal",
                                "report_language"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_rubric_portal.py::test_the_simulator_limits_are_shown_where_the_faculty_scores",
                  "test_progress_portal.py::test_the_simulator_limits_are_read_against_the_objectives_too",
                  "test_evaluation_basis.py::test_the_legacy_snapshot_is_the_code_before_the_change_for_every_other_case"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-09",
        "date": "2026-10-02",
        "title": "TD-56: una aprobación de foto espera su cuenta, nunca se registra bajo otra, y el despliegue lo verifica",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La página docente abre el banco de imágenes en cuanto entra el administrador, antes de que pueda "
                   "existir la cuenta docente que firmó las aprobaciones, y el paquete quedaba importado sin ellas: "
                   "todas las fotos aprobadas seguían en vista neutral hasta reiniciar o reimportar. Ahora una "
                   "aprobación cuya cuenta no existe espera, sin registrarse bajo nadie más, y la primera apertura "
                   "después de crearla la registra; mientras espera, cada apertura lee una vez las cuentas. "
                   "check_database.py --photo-approvals dice, sólo leyendo, si todas están bajo su cuenta."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["image_pack", "image_bank", "check_database"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_td56_photo_approvals_wait_for_their_account.py::test_an_approval_waits_for_its_account_and_is_recorded_once_it_exists",
                  "test_td56_photo_approvals_wait_for_their_account.py::test_an_account_that_is_not_staff_never_receives_an_approval",
                  "test_td56_photo_approvals_wait_for_their_account.py::test_the_runbook_check_says_whether_the_order_held",
                  "test_td56_photo_approvals_wait_for_their_account.py::test_the_repository_pack_names_one_staff_account_for_every_approval"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-10",
        "date": "2026-10-02",
        "title": "TD-59: «General appearance» dice, bajo el resumen del motor, lo que el caso escribió y sigue siendo cierto",
        "scope": {"level": "variant", "variants": ["anaphylaxis_63m_betablocked", "renal_colic_34m",
                                                   "bradycardia_ccb_68m", "bradycardia_bb_54f",
                                                   "bradycardia_hyperk_63m", "trauma_limb_hemorrhage_27m",
                                                   "trauma_hemothorax_41m"]},
        "kind": "technical_defect",
        "reason": ("Desde el 2026-09-21 la región era sólo el resumen del motor y la línea del caso no se mostraba. "
                   "Vuelven, como fragmentos literales de esa línea, los hallazgos estables (la fístula, la marca "
                   "del cinturón, la picadura, las negativas que el caso escribe) y, para el muslo, el apósito que "
                   "sangra mientras no se aplicó nada, y después la herida con lo que el motor registra de su "
                   "sangrado. No se concatena el texto de llegada: la urticaria, el enrojecimiento, el edema, los "
                   "escalofríos y la inquietud no tienen evolución en el motor y no se vuelven a decir. Sólo "
                   "encuentros nuevos."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["clinical_cases", "family_engine", "trauma_hemorrhage", "tools_case_text", "case_text"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_td59_general_appearance_keeps_the_case.py::test_each_line_is_a_verbatim_part_of_what_the_case_wrote",
                  "test_td59_general_appearance_keeps_the_case.py::test_a_stable_finding_is_said_below_the_engine_s_summary",
                  "test_td59_general_appearance_keeps_the_case.py::test_what_has_no_course_in_the_engine_is_not_said_again",
                  "test_td59_general_appearance_keeps_the_case.py::test_the_bleeding_thigh_follows_what_was_applied_to_it",
                  "test_td59_general_appearance_keeps_the_case.py::test_an_encounter_keeps_the_case_it_started_with"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-02-11",
        "date": "2026-10-02",
        "title": "El examen en español: cada línea entera en un idioma, y el tórax reescrito de la anafilaxia va con su caso",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Verificación de traducciones del cierre prepiloto. Un examen de varias líneas se traduce línea a "
                   "línea; el color «flushed» de la anafilaxia no tenía español y dejaba el resumen entero en inglés; "
                   "las líneas del tórax que el motor reescribe (a través del tubo y sin estridor) no estaban en el "
                   "relato del caso y quedaban en inglés aun con el relato aprobado. Ahora son pasajes del caso, con "
                   "su borrador, que se aprueban con él; sin aprobación siguen enteras en inglés (TD-46)."),
        "authorised_by": INSTRUCTION_PREPILOT_CLOSURE,
        "affects": {"modules": ["language", "tools_case_text", "case_text"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_td59_general_appearance_keeps_the_case.py::test_each_line_reads_whole_in_one_language",
                  "test_td59_general_appearance_keeps_the_case.py::test_the_rewritten_chest_is_part_of_the_case_s_narrative"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-01",
        "date": "2026-10-06",
        "title": "Fase 0 (0A-0B): cada orden termina con un destino registrado y las órdenes independientes corren",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La auditoría del motor halló órdenes que desaparecían sin aviso: un ítem no leído retenía todo el "
                   "paquete y una orden nueva escrita al responder la compuerta de razonamiento se perdía. Ahora un "
                   "ledger por orden da a cada una un destino (EXECUTED, HELD_*, RECORDED_NOT_MODELLED, "
                   "UNRECOGNIZED...) con su recibo, un mapa de cobertura del texto registra lo que el lector no "
                   "devolvió, y sólo los grupos dependientes esperan. El lector congelado no se tocó."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["order_ledger", "order_pipeline", "app"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_order_ledger.py::test_every_actionable_text_and_every_order_ends_with_a_fate",
                  "test_phase0_order_ledger.py::test_what_the_reader_did_not_read_never_disappears",
                  "test_phase0_order_ledger.py::test_independent_orders_run_and_a_dependency_waits",
                  "test_phase0_order_ledger.py::test_a_transfusion_written_in_the_gate_follow_up_runs_and_has_a_fate"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-02",
        "date": "2026-10-06",
        "title": "Fase 0 (0C): ningún residente recibe automáticamente el motor heredado PS001",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("R1-03, R1-04 y R2-01 corren sobre PS001, que los documentos del piloto excluyen y que la "
                   "asignación automática seguía ofreciendo. Salen de la asignación automática y de las "
                   "directivas; quedan en el catálogo, el sandbox docente y las pruebas."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["curriculum", "curriculum_runtime"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_phase0_routing.py::test_the_automatic_assignment_never_launches_the_legacy_engine",
                  "test_phase0_routing.py::test_a_directive_cannot_reach_a_legacy_challenge"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-03",
        "date": "2026-10-06",
        "title": "Fase 0 (0D): un envío se escribe antes de correr, corre una vez y no se pierde",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Un doble clic perdía la orden sin rastro y una segunda ejecución concurrente dejaba la sesión en "
                   "conflicto con su propio guardado. Ahora cada envío tiene identidad, se guarda antes de correr, "
                   "una ejecución interrumpida se deshace y se reintenta una vez, y fastReruns=false impide la "
                   "ejecución concurrente."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["submission_guard", "curriculum_runtime", "app"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_phase0_submission_guard.py::test_a_second_click_on_the_same_form_executes_nothing_more",
                  "test_phase0_submission_guard.py::test_a_reload_after_processing_re_executes_nothing",
                  "test_phase0_submission_guard.py::test_a_run_stopped_part_way_is_undone_and_the_order_runs_once"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-04",
        "date": "2026-10-06",
        "title": "Fase 0 (0E-0F): esperar avanza el reloj, reevaluar es una mirada inmediata y un evento crítico corta la espera",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Wait 20 minutes» no se entendía, «reassess» tomaba 0 minutos y mostraba signos previos al "
                   "tratamiento bajo «After...», una orden para más tarde corría de inmediato y ningún evento "
                   "interrumpía una espera de 120 minutos. Ahora la capa de tiempo traduce la espera, la mirada "
                   "inmediata (2 minutos) y registra las órdenes futuras sin ejecutarlas, y el motor detiene la "
                   "espera en el minuto del primer evento crítico. Las trayectorias del catálogo de hipoglicemia "
                   "esperan el resto del intervalo, como antes."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["time_semantics", "family_engine", "event_provenance", "catalog_trajectories", "app"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_time_and_events.py::test_a_wait_is_a_reassessment_after_its_minutes",
                  "test_phase0_time_and_events.py::test_reassess_without_a_number_is_a_look_at_the_bedside",
                  "test_phase0_time_and_events.py::test_an_order_for_later_never_runs_now",
                  "test_phase0_time_and_events.py::test_a_long_wait_stops_at_the_first_critical_event"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-05",
        "date": "2026-10-06",
        "title": "Fase 0 (0G-0H): un paro es un paro, el potasio del laboratorio es el del motor y cada evento dice su origen",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Tres familias anunciaban un paro mientras el monitor mostraba pulso y presión, una frecuencia de "
                   "0 se rotulaba «sinus bradycardia» y el potasio del laboratorio quedaba en el valor del caso. "
                   "Ahora el paro es el del motor (sin pulso, sin presión, examen de paro, mensaje acordado y nada "
                   "más ejecutable), el laboratorio lee el estado, y cada evento lleva clase de causa, severidad y "
                   "prevenibilidad. El Trace agrega observación, limitaciones y versiones."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["observation_consistency", "event_provenance", "trace_phase0", "family_engine",
                                "anaphylaxis_reaction", "trauma_hemorrhage", "bradycardia_toxicology", "app"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_observation_and_provenance.py::test_an_untreated_arrest_is_the_engines_arrest_and_nothing_contradicts_it",
                  "test_phase0_observation_and_provenance.py::test_the_hyperkalaemia_laboratory_potassium_reads_the_engine",
                  "test_phase0_observation_and_provenance.py::test_every_event_of_the_course_declares_where_it_comes_from",
                  "test_phase0_observation_and_provenance.py::test_the_trace_records_observation_limitations_and_versions"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-06",
        "date": "2026-10-06",
        "title": "Fase 0 (0I): el registro nunca asienta contra el residente lo que decidió una limitación",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("El tamizaje lee el destino de cada orden (también la retenida por razonamiento y nunca "
                   "respondida, desde el ledger del encuentro): una orden no leída, retenida, registrada sin "
                   "modelo o ejecutada tarde por el simulador vuelve «reading» lo que habría sido «met»; nada "
                   "después de un paro no modelado es evaluable; un evento con guion, una limitación del motor o un "
                   "evento precedido por una orden que el simulador no ejecutó nunca apoya una retroalimentación "
                   "negativa. Ningún puntaje, peso ni definición cambió."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["rubric_screening"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_phase0_guards.py::test_rule_a_an_order_the_reader_did_not_understand_is_not_an_omission",
                  "test_phase0_guards.py::test_rule_b_an_order_written_in_time_and_run_late_by_the_simulator_is_not_a_delay",
                  "test_phase0_guards.py::test_rule_d_a_scripted_unpreventable_event_never_supports_negative_feedback",
                  "test_phase0_guards.py::test_rule_e_nothing_after_an_unmodelled_arrest_is_assessable",
                  "test_phase0_guards.py::test_rule_d_an_order_held_for_its_reasoning_and_never_answered_is_read_from_the_encounter_ledger"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-07",
        "date": "2026-10-06",
        "title": "Fase 0 (0J): lo que halló la batería de aceptación — órdenes que aún desaparecían e infusiones que no se detenían",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Arrange urgent hemodialysis», «Keep him NPO» u «Organize dialysis» no producían orden ni "
                   "destino, ni el nombre de una orden sin verbo ni dosis («- Aspirin» en una lista, «Cefepime now», "
                   "«Heparin drip», «CPR now»: TD-45 (a)), ni una orden escrita tras una intención o una necesidad "
                   "(«We should start heparin», «Need a chest X-ray», «Necesitamos hemocultivos», «Le daría "
                   "cefepima»); ahora quedan UNRECOGNIZED con su recibo, y una nota, un resultado o la medicación "
                   "habitual no. Las muletillas del inicio de una cláusula se reconocen como palabras enteras (antes "
                   "«ecg» se leía «cg» y «solicito», «licito»), y cada orden conserva el texto con que se escribió, "
                   "también una llamada, una pregunta del lector o una reevaluación (la cláusula que dice cuándo). "
                   "Una orden escrita junto a la respuesta a una aclaración no corre y su recibo lo dice, en vez de "
                   "«not understood». «Stop the epinephrine infusion» llegaba al "
                   "motor como un ajuste de ninguna infusión y la adrenalina seguía corriendo; ahora toma el nombre "
                   "de la única infusión que sus palabras nombran (también «Suspender la infusión de glucosado», "
                   "ejemplo de TD-45 (g): el lector sigue igual y la sala nombra la infusión). Una orden no "
                   "ejecutada se cita con sus propias palabras y no con las de otra orden del mismo envío. Un "
                   "evento causado por un tratamiento nombra, en la página, las órdenes ejecutadas de su causa, y "
                   "un problema del ledger queda como limitación del turno en el Trace."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["order_ledger", "order_pipeline", "event_provenance", "app"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_acceptance_findings.py::test_an_order_no_vocabulary_knows_is_not_understood_never_gone",
                  "test_phase0_acceptance_findings.py::test_the_name_of_an_order_alone_is_an_order_never_gone",
                  "test_phase0_acceptance_findings.py::test_a_name_in_a_note_a_result_or_the_history_is_not_an_order",
                  "test_phase0_acceptance_findings.py::test_every_order_keeps_the_words_it_was_written_with",
                  "test_phase0_acceptance_findings.py::test_the_front_of_a_word_is_never_cut_as_a_filler",
                  "test_phase0_acceptance_findings.py::test_an_order_beside_the_answer_to_a_question_is_said_not_run_not_misunderstood",
                  "test_phase0_acceptance_findings.py::test_stop_the_infusion_stops_the_infusion_its_words_name",
                  "test_phase0_acceptance_findings.py::test_an_order_not_carried_out_is_quoted_with_its_own_words",
                  "test_phase0_acceptance_findings.py::test_a_treatment_event_names_the_executed_orders_of_its_cause_from_the_ledger"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-08",
        "date": "2026-10-06",
        "title": "Fase 0 (0J): el paro de la bradicardia se lee de la frecuencia que muestra el monitor",
        "scope": {"level": "family", "family": "bradycardia"},
        "kind": "technical_defect",
        "reason": ("El paro se calculaba con la frecuencia previa a las catecolaminas mientras el monitor mostraba "
                   "la frecuencia con ellas: un paciente con adrenalina a 10 mcg/min, mostrado a 38/min, paraba "
                   "en el mismo minuto que sin ella. Ahora el umbral de paro (20/min, sin cambio) se lee de la "
                   "frecuencia mostrada. Sin catecolaminas nada cambia; las magnitudes son las del motor."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["family_engine"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_acceptance_findings.py::test_an_adrenaline_infusion_the_monitor_shows_holds_off_the_arrest"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-09",
        "date": "2026-10-06",
        "title": "Fase 0 (0J): el paro de la anafilaxia dice que la adrenalina se dio y se agotó, y el del hemotórax es una limitación",
        "scope": {"level": "variant", "variants": ["anaphylaxis_29f", "anaphylaxis_63m_betablocked",
                                                   "trauma_hemothorax_41m"]},
        "kind": "technical_defect",
        "reason": ("Tras una dosis que se agotó, el paro decía «untreated anaphylaxis... Adrenaline was the "
                   "treatment that was missing» a quien la había dado; ahora lo dice tal como ocurrió (texto nuevo "
                   "en inglés, pendiente de revisión docente en español, TD-46). El paro del hemotórax, al que "
                   "nada del simulador detiene porque el pabellón no está modelado, se declara ENGINE_LIMITATION y "
                   "NOT_PREVENTABLE_IN_SIMULATOR."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["anaphylaxis_reaction", "event_provenance"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_acceptance_findings.py::test_the_anaphylaxis_arrest_after_a_dose_that_wore_off_says_so",
                  "test_phase0_acceptance_findings.py::test_the_haemothorax_arrest_is_the_engine_s_limitation_and_the_limb_arrest_is_preventable"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-10",
        "date": "2026-10-06",
        "title": "Fase 0 (0J-0K): batería de aceptación de los 31 casos y congelamiento del piloto",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("Cada caso del banco corre los escenarios A-K y las propiedades del curso, por el motor y por la "
                   "página real con recarga. pilot_freeze declara la decisión de cada caso y sus limitaciones; el "
                   "manifiesto se genera del código. trauma_hemothorax_41m queda excluido: no se sortea para un "
                   "residente ni se ofrece en las directivas, y sigue en el sandbox docente."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["pilot_acceptance", "pilot_freeze", "tools_pilot_freeze", "cognitive_generator",
                                "encounter_directives"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_phase0_acceptance_battery.py::test_an_accepted_case_passes",
                  "test_phase0_acceptance_battery.py::test_an_excluded_case_fails_where_its_exclusion_says_and_nowhere_else",
                  "test_phase0_acceptance_page.py::test_the_case_on_the_page",
                  "test_phase0_acceptance_findings.py::test_the_excluded_case_is_never_drawn_for_a_resident",
                  "test_phase0_pilot_freeze.py::test_the_published_manifest_is_the_one_the_code_produces"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-11",
        "date": "2026-10-06",
        "title": "Fase 0 (0J): una reevaluación sólo espera lo que una respuesta puede completar",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Una reevaluación escrita junto a una orden que ninguna respuesta completa (un dispositivo de "
                   "oxígeno que el encuentro no tiene, «Stop the infusion» sin nombre) quedaba retenida con ella y, "
                   "como la página no guarda una pregunta sola, terminaba sin correr nunca; el aviso decía «Held "
                   "until you answer». Ahora espera sólo cuando la página guarda lo retenido para una respuesta (la "
                   "misma prueba de pending_family_orders), corre en otro caso, y el aviso dice lo que no se hizo. "
                   "El texto nuevo, en inglés, espera su español (TD-46)."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0,
        "affects": {"modules": ["order_pipeline"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_acceptance_findings.py::test_a_reassessment_written_with_an_order_no_answer_completes_runs",
                  "test_phase0_acceptance_findings.py::test_the_page_never_says_held_when_no_answer_is_awaited",
                  "test_oxygen_device_phrasing.py::test_a_held_turn_names_the_orders_it_is_holding"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-12",
        "date": "2026-10-06",
        "title": "Cierre de la Fase 0: una orden cuyo nombre ningún vocabulario conoce no desaparece",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("Escrita como se escribe una orden (sola en una lista o en una frase de nombres, con dosis, vía o "
                   "pauta y sin verbo, tras «Necesitamos», donde va el nombre después de un verbo de orden, o después "
                   "del problema que trata), una orden con un nombre que ningún vocabulario conocía («Zyvox.», "
                   "«- Plasmaféresis», «Zyvox IV») desaparecía, y un nombre conocido de la misma frase con ella "
                   "(«Zyvox and ceftriaxone.», «Sepsis, ceftriaxone.»). Ahora queda UNRECOGNIZED con su recibo, en la "
                   "capa posterior al lector (el lector V3 no cambia). Una nota, un hallazgo, la historia, un "
                   "resultado, una negación, una pregunta, el razonamiento o lo que dijeron otros siguen siendo eso. "
                   "Una falsa alarma sólo pide escribir de nuevo: no ejecuta nada ni cuenta en contra. Los nombres "
                   "escritos donde también podría haber una nota («Sepsis: zyvox.», «If hypotensive, zyvox.», "
                   "«Zyvox 600»), los que siguen con «with/con» a un nombre conocido que el lector leyó («Give "
                   "ceftriaxone with zyvox») y los que se escriben como un verbo o un participio solos "
                   "(«Suctioning.», «Lavado.», «Suboxone.») no se dicen como orden: quedan en el registro, sin "
                   "recibo, y la regla A no lee una omisión contra ellos. «Taponamiento.» solo ya no desaparece (es "
                   "también el taponamiento de la herida en la hemorragia de la extremidad), y «Hacer "
                   "taponamiento» ya no se dice «no entendido» después de correr como control de la hemorragia. El "
                   "congelamiento declara la garantía exacta y lo que queda sin ver (G-READER-V3; TD-69)."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0_CLOSURE,
        "affects": {"modules": ["order_ledger", "order_pipeline", "rubric_screening", "pilot_freeze"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_unknown_names.py::test_an_order_no_vocabulary_names_is_not_understood_never_gone",
                  "test_phase0_unknown_names.py::test_a_known_name_beside_an_unknown_one_is_not_lost_with_it",
                  "test_phase0_unknown_names.py::test_a_note_a_report_or_reasoning_is_not_made_an_order",
                  "test_phase0_unknown_names.py::test_the_course_is_the_one_it_would_be_without_the_unknown_order",
                  "test_phase0_unknown_names.py::test_a_flagged_name_is_never_read_as_an_omission",
                  "test_phase0_unknown_names.py::test_names_where_a_note_could_also_be_are_kept_silently_and_guard_the_omission",
                  "test_phase0_unknown_names.py::test_names_the_coverage_cannot_call_an_order_are_kept_silently_and_guard_the_omission",
                  "test_phase0_unknown_names.py::test_a_note_a_state_or_a_known_name_is_not_kept_as_unread_words",
                  "test_phase0_unknown_names.py::test_an_order_the_reader_read_is_not_also_said_not_understood"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-13",
        "date": "2026-10-06",
        "title": "F0-12: la orden escrita después de la respuesta a una aclaración corre como orden propia",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La respuesta a la pregunta de una orden retenida la completa sola («0.1 mcg/kg/min»); la orden "
                   "escrita después («Also give 500 mL LR.») se guarda como un envío propio, con el minuto en que se "
                   "escribió, y se lee a continuación como cualquier orden: compuerta de razonamiento, preguntas, "
                   "destino y recibo propios. Nunca completa ni cambia la orden retenida. Si la respuesta deja algo "
                   "retenido, la orden de después conserva el recibo protegido. El ledger guarda además la dosis y "
                   "la velocidad con que corrió una orden retenida que la respuesta completó. El congelamiento lo "
                   "declara (G-ANSWER-ORDER; TD-70)."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0_CLOSURE,
        "affects": {"modules": ["app", "order_pipeline", "order_ledger", "submission_guard", "pilot_freeze"],
                    "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_phase0_answer_parity.py::test_the_held_order_resolves_and_the_new_order_enters_the_normal_pipeline",
                  "test_phase0_answer_parity.py::test_the_new_order_never_completes_or_changes_the_held_one",
                  "test_phase0_answer_parity.py::test_an_answer_that_leaves_the_held_order_waiting_keeps_the_protected_receipt",
                  "test_phase0_submission_guard_on_postgres.py::test_an_order_written_after_an_answer_is_saved_with_it_and_runs_once"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-06-14",
        "date": "2026-10-06",
        "title": "F0-11: las frases nuevas de la Fase 0 en español, con las palabras citadas como se escribieron",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("El piloto corre también en español: cada frase que la Fase 0 agregó a la sala (recibos del "
                   "ledger, paquete parcial, mirada en la cabecera, espera interrumpida y sus eventos, paro, límite de "
                   "120 minutos, envío interrumpido, orden después de una respuesta, flujo por omisión, paro de la "
                   "anafilaxia) se dice entera en español, antes de las reglas de palabras; las palabras de la persona "
                   "residente citadas en ellas quedan intactas. La redacción espera la firma docente "
                   "(docs/revision/F0_11_FRASES_ES.md)."),
        "authorised_by": INSTRUCTION_2026_10_06_PHASE0_CLOSURE,
        "affects": {"modules": ["language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_phase0_spanish.py::test_each_new_sentence_is_said_whole_in_spanish_and_unchanged_in_english",
                  "test_phase0_spanish.py::test_the_resident_s_quoted_words_are_never_translated",
                  "test_phase0_spanish.py::test_the_room_says_each_receipt_through_the_reading_language"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-01",
        "date": "2026-10-08",
        "title": "XR-18: la aclaración de la vía oral con el paciente que no puede tragar, en inglés y en español",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("«until the airway is protected» podía sugerir que proteger la vía aérea basta para que la vía oral "
                   "sea segura. Texto docente final, en los dos idiomas: «…until oral administration is safe.» · "
                   "«…hasta que sea seguro administrar por vía oral.», con V-5 para el estado (somnoliento, "
                   "obnubilado, sin respuesta). Sólo redacción: la lógica de la vía, los estados que la permiten "
                   "(glucose_rescue.ORAL_SAFE_MENTAL) y el estado clínico no cambian. Es la única diferencia del "
                   "guion oral_while_not_alert frente al registro de preservación, que no se regenera. Decisión docente "
                   "del 2026-10-07 (X-1, XR-18 REVISE); IG-5."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["family_engine", "language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_b5_x1_spanish.py::test_xr18_the_oral_route_question_in_both_languages",
                  "test_hypoglycemia_preservation.py::test_every_trajectory_matches_the_record_except_declared_corrections"],
        "preservation": {"variants": ["hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine"],
                         "scripts": ["oral_while_not_alert"]},
    },
    {
        "id": "C-2026-10-08-02",
        "date": "2026-10-08",
        "title": "TD-81: el relato en español de los 30 casos del piloto, atado a las versiones que aprobó la docencia",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("La docencia aprobó el relato en español de los 30 casos del piloto, cada uno en su versión exacta "
                   "(lote 0, R1 a R6; 2026-10-07 y 2026-10-08). Se aplicaron una vez los 11 cambios aprobados de "
                   "pasajes en 10 casos (T-1 «crépitos», T-2 «defensa», T-3 «confuso», P-1) y las 30 aprobaciones "
                   "quedan en case_text/es/approvals.json (variant_id, version, decision; sin identidad de quien "
                   "revisó). El caso del sandbox docente (trauma_hemothorax_41m) sigue en inglés. Sólo el español: "
                   "el inglés, el corpus fijo y la clínica no cambian. IG-1, 6cdc77b."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["case_text"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_case_text_approvals.py::test_the_committed_narrative_pack_is_what_the_faculty_approved",
                  "test_case_text_approvals.py::test_with_an_empty_database_the_thirty_cases_read_in_spanish_and_the_sandbox_case_in_english",
                  "test_case_text_approvals.py::test_the_faculty_panel_counts_thirty_approved_and_the_sandbox_case_pending"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-03",
        "date": "2026-10-08",
        "title": "TD-81: la rúbrica en español (D1 a D5), atada a las versiones que aprobó la docencia",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("La docencia aprobó los cinco dominios de la rúbrica en español (RUB, 2026-10-07): D1 a D3 como "
                   "estaban, D4 con R-1 (revisar/vigilar) y D5 con la opción b. Las 5 aprobaciones quedan en "
                   "rubric_text/es/approvals.json (domain_id, version, decision). Estructura, niveles 0-3, puntaje y "
                   "la rúbrica inglesa no cambian. IG-2, 6e09682."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["rubric_text"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_case_text_approvals.py::test_the_committed_rubric_pack_is_what_the_faculty_approved",
                  "test_case_text_approvals.py::test_with_an_empty_database_the_five_domains_read_in_the_approved_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-04",
        "date": "2026-10-08",
        "title": "TD-82 y TD-85: lo que dicen el paro y la recaída (K-18, K-E5, K-E6, K-E16)",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisiones docentes del 2026-10-07 (K-18, K-E5, K-E6, K-E16) y del 2026-10-08 (TD-85). El paro "
                   "de la anafilaxia tras una dosis dice que la adrenalina «no logró mantener la reacción bajo "
                   "control» (cierto en la 29f y en la 63m con betabloqueo), su etiqueta es «paro circulatorio por "
                   "anafilaxia sin adrenalina eficaz», el de la bradicardia «paro circulatorio por bradicardia "
                   "profunda», la saturación «84%»; en la sala en español, «Paro circulatorio por bradicardia "
                   "profunda.» y «La reacción anafiláctica vuelve.». Sólo cambian las palabras: el disparador, el "
                   "minuto, la clase de causa, la prevenibilidad, la gravedad y la fisiología quedan como estaban "
                   "(equivalencia con 8ff41a4 en guiones fijos de los 30 casos). IG-3, 7cf3930."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["anaphylaxis_reaction", "event_provenance", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_b5_event_wording.py::test_the_anaphylaxis_arrest_label_is_true_with_and_without_a_dose",
                  "test_b5_event_wording.py::test_the_arrest_after_a_dose_says_the_adrenaline_did_not_keep_the_reaction_under_control",
                  "test_b5_event_wording.py::test_the_bradycardia_arrest_is_named_in_the_approved_terminology",
                  "test_b5_event_wording.py::test_the_reaction_that_returns_is_said_in_the_approved_terminology"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-05",
        "date": "2026-10-08",
        "title": "TD-83, TD-51, TD-52 y TD-84: el examen dice el estado del motor",
        "scope": {"level": "general"},
        "kind": "clinical_decision_applied",
        "reason": ("Decisiones docentes del 2026-10-07 (A-2, A-6, A-6a, A-6b, A-7-49m, A-8a, A-9, A-10/A-11) y del "
                   "2026-10-08 (TD-84). El edema pulmonar agotado se lee como agotamiento; la 49m conserva su examen "
                   "grave mientras su obstrucción no mejora, leído en el estado de cada examen y no en la orden ni en "
                   "el fármaco de inducción; la frecuencia del opioide con ventilación asistida dice de quién es; el "
                   "examen inglés de los opioides dice «Pupils are small and reactive.». Sólo cambian las frases del "
                   "examen: la fisiología, los signos vitales, los eventos, los destinos y la trayectoria no cambian "
                   "(equivalencia con 8ff41a4 en guiones fijos de los 30 casos). IG-4, 30334bb."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["family_engine", "language", "spanish_drafts"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_b5_examination_by_state.py::test_the_exhausted_oedema_reads_as_exhaustion_and_never_as_increased_effort",
                  "test_b5_examination_by_state.py::test_the_intubated_49m_reads_a6b_by_his_state_not_by_the_intubation_or_the_drug",
                  "test_b5_examination_by_state.py::test_the_24f_reads_as_before",
                  "test_b5_examination_by_state.py::test_the_opioid_rate_says_whose_it_is",
                  "test_b5_examination_by_state.py::test_the_opioid_pupils_read_the_same_in_english_and_spanish"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-06",
        "date": "2026-10-08",
        "title": "TD-79 y TD-80: X-1, la sala en español sin inglés no declarado ni claves internas",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("Las 105 decisiones de X-1 (2026-10-07): los fármacos en español en la sala y en los documentos que "
                   "se ofrecen en español (V-9); las preguntas sobre una orden enteras en español, y en inglés con el "
                   "fármaco que el residente escribió o la etiqueta de la clase, nunca una clave interna (XR-05 b, "
                   "V-1, X1-C27 e, X1-C28); la compuerta, los rótulos, el monitor, el ECG, los tratamientos, las "
                   "pantallas del cierre, el aviso de la foto y las frases del motor de R-4. Las claves y los valores "
                   "guardados no cambian y el lector congelado no se tocó. El centinela de los 30 casos no halla "
                   "inglés no intencional; 11 textos fuera del inventario esperan redacción docente (TD-86). IG-5, "
                   "71aeb08."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["language", "app", "family_engine", "report_presentation", "report_language",
                                "family_reports", "resuscitation_room", "clinical_scene", "management_trace_report"],
                    "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_b5_x1_spanish.py::test_each_question_is_said_whole_in_the_approved_spanish",
                  "test_b5_x1_spanish.py::test_a_dose_question_names_the_drug_the_resident_wrote",
                  "test_b5_x1_spanish.py::test_the_internal_keys_are_cleaned_in_both_languages",
                  "test_b5_x1_spanish.py::test_the_decision_review_record_names_its_drugs_in_spanish",
                  "test_spanish_sentinel.py::test_a_spanish_encounter_shows_no_english"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-07",
        "date": "2026-10-08",
        "title": "TD-80 y TD-86: lo que halló la revisión adversarial de IG-3 a IG-5, y el encabezado del intento repetido",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("La revisión adversarial del diff de IG-3 a IG-5 halló cuatro defectos, confirmados con sondas, y la "
                   "regresión de v0.8.1 halló un quinto. H-1: la pregunta de la vía había tomado la redacción de XR-05 "
                   "(b), que es de la pregunta de dosis (X1-C01), y en español salía entera en inglés con un fármaco de "
                   "dos palabras; vuelve a nombrar lo que nombraba antes, con la clase por su etiqueta y no por su clave "
                   "(V-1, TD-80), y en español se dice entera. H-2: los nombres de V-9 y las reglas de una palabra de "
                   "IG-5 traducían dentro de lo que escribió el residente; esas palabras se apartan antes de las reglas, "
                   "como ya se apartaba lo que va entre comillas. H-3: el centinela contaba como español los nombres de "
                   "las ranuras de las plantillas ({given}, {drug}…). H-4: ES-P2 reconocía cualquier línea que empezara "
                   "con «Ask about»; ahora sólo los temas de la historia. El encabezado inglés del intento repetido se "
                   "escribe otra vez como en v0.8.1; en español sigue el catálogo (P-03). La última línea de una orden "
                   "retenida («Also recognized but not executable in this build: …») no tiene español aprobado: queda "
                   "como está, con la lista del residente intacta (TD-86, ES-P12)."),
        "authorised_by": INSTRUCTION_2026_10_08_B5,
        "affects": {"modules": ["language", "family_engine", "app", "tools_spanish_sentinel"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_b5_x1_spanish.py::test_the_route_question_keeps_its_own_wording",
                  "test_b5_x1_spanish.py::test_what_the_resident_wrote_is_never_said_in_spanish",
                  "test_b5_x1_spanish.py::test_the_carry_forward_heading_in_both_languages",
                  "test_spanish_sentinel.py::test_a_template_slot_is_not_a_spanish_word",
                  "test_spanish_sentinel.py::test_a_pending_item_is_recognised_only_with_its_own_english"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-08",
        "date": "2026-10-08",
        "title": "TD-86: ES-P1 a ES-P7 en español, con la redacción que decidió la docencia",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("La docencia decidió el 2026-10-08 siete textos que la sala mostraba en inglés: la ayuda del "
                   "selector de idioma (ES-P1), «Preguntar por: {tema}» con el nombre del tema en español (ES-P2), "
                   "«Última respuesta» (ES-P3), «Ficha clínica · examen · resultados · registro de tratamientos» "
                   "(ES-P4), la frase de gastroenterología con su redacción exacta (ES-P5), «unidades» y nunca «UI» "
                   "en una dosis en unidades (ES-P6) y «Control de la hemorragia» y «Glóbulos rojos» como nombres "
                   "de respaldo (ES-P7). Sólo cambia lo que se muestra en español: el inglés, el disparador, el "
                   "momento, la hemoglobina, la interconsulta, el intervalo de reevaluación, la dosis y la vía no "
                   "cambian. ES-P8 a ES-P12 esperan la decisión docente; las variantes de ES-P5 con la presión "
                   "sistólica no estaban en la decisión y quedan en inglés (ES-P13)."),
        "authorised_by": INSTRUCTION_2026_10_08_ESP,
        "affects": {"modules": ["app", "language", "report_language", "report_presentation", "family_reports",
                                "tools_spanish_sentinel"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_b5_x1_spanish.py::test_es_p1_p3_p4_the_selector_help_and_the_folds_after_the_close",
                  "test_b5_x1_spanish.py::test_es_p2_the_history_topic_the_room_writes_for_the_resident",
                  "test_b5_x1_spanish.py::test_es_p5_the_gastroenterology_deferral_in_the_exact_approved_words",
                  "test_b5_x1_spanish.py::test_es_p6_a_dose_in_units_says_unidades_never_ui",
                  "test_b5_x1_spanish.py::test_es_p7_an_action_without_its_label_by_its_kind",
                  "test_spanish_sentinel.py::test_es_p1_to_p7_are_decided_and_no_line_of_the_walk_is_pending",
                  "test_spanish_sentinel.py::test_a_spanish_encounter_shows_no_english"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-09",
        "date": "2026-10-08",
        "title": "TD-86: ES-P8 a ES-P13 en español, con la redacción que decidió la docencia",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("La docencia decidió el 2026-10-08 los textos que quedaban en inglés fuera del recorrido del "
                   "centinela: las 15 aclaraciones del lector sobre lo que no está activo (ES-P8a a ES-P8o, con "
                   "{fármaco} y la lista de infusiones en curso por su nombre V-9), la base de la dosis de ácido "
                   "tranexámico sin dosis escrita (ES-P9), la fibrilación ventricular por una prueba de esfuerzo o "
                   "por una arteria ocluida dos horas (ES-P10a y ES-P10b), la última línea de una orden retenida "
                   "con la lista del residente tal como la escribió (ES-P12) y la frase de gastroenterología con "
                   "la presión sistólica, sola o con la hemoglobina (ES-P13). Cada texto se dice entero en la capa "
                   "de idioma: el lector congelado, sus disparadores y su ejecución no cambian, y tampoco la dosis "
                   "de carga de 1 g, el momento y la fisiología del paro, la interrupción, la procedencia, el "
                   "intervalo de 15 minutos ni la interconsulta. ES-P11 («endoscopy performed») queda canónico: "
                   "ninguna pantalla del residente lo muestra y no se crea una ruta nueva. El mini-pase adversarial "
                   "de la capa de idioma corrigió, dentro de lo aprobado: las palabras del residente se apartan antes "
                   "de decir en español cualquier frase de la sala («Finish now» escrito por el residente queda como "
                   "lo escribió), sin tope de largo para su lista o su cita, y «unidades» (ES-P6) también en una "
                   "dosis por kilo («80 unidades/kg») y por boca."),
        "authorised_by": INSTRUCTION_2026_10_08_ESP8,
        "affects": {"modules": ["language", "tools_spanish_sentinel"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": ["test_b5_x1_spanish.py::test_es_p8_the_frozen_readers_clarifications_in_the_approved_words",
                  "test_b5_x1_spanish.py::test_es_p8i_p8j_the_drug_slot_by_its_v9_name",
                  "test_b5_x1_spanish.py::test_es_p8g_the_running_infusions_are_the_engines_names_said_by_v9",
                  "test_b5_x1_spanish.py::test_es_p9_the_tranexamic_acid_dose_basis_keeps_its_1_g",
                  "test_b5_x1_spanish.py::test_es_p10_ventricular_fibrillation_in_both_variants",
                  "test_b5_x1_spanish.py::test_es_p11_endoscopy_performed_stays_canonical",
                  "test_b5_x1_spanish.py::test_es_p12_the_held_orders_last_line_keeps_the_residents_list_as_written",
                  "test_b5_x1_spanish.py::test_es_p13_the_gastroenterology_deferral_for_each_reason",
                  "test_b5_x1_spanish.py::test_what_the_resident_wrote_is_never_said_in_spanish",
                  "test_b5_x1_spanish.py::test_a_room_sentence_the_resident_wrote_stays_theirs",
                  "test_b5_x1_spanish.py::test_a_long_list_the_resident_wrote_is_kept_whole",
                  "test_b5_x1_spanish.py::test_es_p6_a_dose_in_units_says_unidades_never_ui",
                  "test_spanish_sentinel.py::test_no_faculty_wording_is_still_pending_outside_the_walk",
                  "test_spanish_sentinel.py::test_a_spanish_encounter_shows_no_english"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-08-10",
        "date": "2026-10-08",
        "title": "La prueba del aspecto general que dependía del orden: «antes de aprobar» sin relato instalado",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La suite completa sobre el primer candidato final (2dc09e4) falló en "
                   "test_td59_general_appearance_keeps_the_case::test_each_line_reads_whole_in_one_language, sólo "
                   "después del recorrido del centinela en el mismo proceso. Reproducida con el par, y también en "
                   "189f47e: no la causó esta ronda. La sala instala para todo el proceso el relato aprobado "
                   "(case_text.install), como debe; la prueba medía «antes de aprobar» sin quitarlo y leía en español "
                   "la línea del caso. El estado compartido estaba en la prueba, no en la aplicación: la prueba fija "
                   "su precondición (ningún relato instalado) y sigue protegiendo lo mismo. El código de la aplicación "
                   "no cambia."),
        "authorised_by": INSTRUCTION_2026_10_08_ESP8,
        "affects": {"modules": ["test_td59_general_appearance_keeps_the_case"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_td59_general_appearance_keeps_the_case.py::test_each_line_reads_whole_in_one_language",
                  "test_spanish_sentinel.py::test_a_spanish_encounter_shows_no_english"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-15-01",
        "date": "2026-10-15",
        "title": "E2b: un Send no deja visible un bedside anterior",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("En el piloto 9abe6e58 se reprodujo el defecto tras varios Reassess: la respuesta de 23 min "
                   "mostraba FC 133 mientras el monitor visible conservaba 132 y aparecía ghosting. El atajo "
                   "fast_path omitía el bedside durante el rerun que procesaba una entrega durable; se desactiva "
                   "sólo ese atajo. Write-ahead, idempotencia, estado clínico y ejecución de la orden no cambian."),
        "authorised_by": INSTRUCTION_2026_10_15_PREPHASE1,
        "affects": {"modules": ["submission_guard"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": ["test_prepilot_smoke_order.py::test_durable_pending_submission_never_skips_the_bedside"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-15-02",
        "date": "2026-10-15",
        "title": "E1: los errores de conexión y rollback del store no llegan crudos a la pantalla",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La adquisición/liberación de una conexión ocurría fuera del bloque que convertía errores del "
                   "driver a AccountError; además un rollback sobre una conexión perdida podía fallar y sustituir "
                   "el error sanitizado. Ambos bordes devuelven ahora el mismo mensaje genérico y el log conserva "
                   "sólo clase y ubicación, nunca el mensaje potencialmente sensible del driver."),
        "authorised_by": INSTRUCTION_2026_10_15_PREPHASE1,
        "affects": {"modules": ["account_store"], "versions": {}},
        "clinical_relevance": "none",
        "tests": [
            "test_prephase1_account_store_errors.py::test_connection_acquisition_failure_is_sanitized",
            "test_prephase1_account_store_errors.py::test_rollback_failure_cannot_replace_the_sanitized_error",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-10-15-03",
        "date": "2026-10-15",
        "title": "Nuevo reader freeze pre-Fase 1: se acepta el estado post-V3 ya desplegado",
        "scope": {"level": "general"},
        "kind": "policy",
        "reason": ("La auditoría pre-Fase 1 comprobó que family_parser.py había recibido cuatro correcciones el "
                   "2026-10-11 después del freeze V3, mientras los otros cuatro archivos del conjunto seguían "
                   "idénticos. Esas correcciones ya forman parte del piloto probado y no se revierten. Se congelan "
                   "los cinco blobs exactos en test_prephase1_reader_freeze.py; este cierre no modifica el lector "
                   "ni abre la validación externa, el corpus, V3 o los baselines."),
        "authorised_by": INSTRUCTION_2026_10_15_PREPHASE1,
        "affects": {"modules": ["family_parser", "shared_order_language", "shared_order_quantities",
                                "active_order_context", "weight_based_doses"], "versions": {}},
        "clinical_relevance": "none",
        "tests": ["test_prephase1_reader_freeze.py::test_prephase1_reader_freeze_is_exact"],
        "preservation": None,
    },
    {
        "id": "C-2026-10-15-04",
        "date": "2026-10-15",
        "title": "Gobernanza de presentación: pacing preparation y Magnesio sérico",
        "scope": {"level": "general"},
        "kind": "text",
        "reason": ("Se registra como presentación aceptada la etiqueta Serum magnesium → Magnesio sérico, ya "
                   "presente en la capa de idioma, y se agrega la presentación española del rótulo de "
                   "pacing_preparation que alcanzaba el Management Trace en inglés: «preparación para marcapasos "
                   "transcutáneo registrada; estimulación no iniciada». No cambia el texto escrito por el residente, "
                   "el lector, la acción ejecutada, la fisiología ni el registro canónico en inglés."),
        "authorised_by": INSTRUCTION_2026_10_15_PREPHASE1,
        "affects": {"modules": ["language"], "versions": {}},
        "clinical_relevance": "cosmetic",
        "tests": [
            "test_prephase1_language_governance.py::test_pacing_preparation_trace_label_has_spanish_presentation",
            "test_prephase1_language_governance.py::test_serum_magnesium_keeps_the_approved_spanish_label",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-10-17-01",
        "date": "2026-10-17",
        "title": "Hosted: un solo fragmento nombrado para todo el workspace del encuentro",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La reproducción mínima en Streamlit Cloud toleró más de veinte Sends sin duplicar bedside, "
                   "Management ni formulario cuando todo el bloque interactivo vivía dentro de un único fragmento "
                   "nombrado. El encuentro real adopta ese patrón. El callback conserva capture y no solicita "
                   "otro rerun: el evento del widget dentro del fragmento ya dispara un único rerun. En ese mismo "
                   "run el fragmento repite recover/write-ahead, procesa la submission antes de emitir UI, marca "
                   "la entrada procesada y guarda, y luego continúa para dibujar una sola interfaz actualizada. "
                   "No existe un segundo rerun para el Send ordinario. El bedside deja de abrir un fragmento "
                   "anidado. Como el cuerpo del fragmento corre en su propio contexto, reinstala también el selector "
                   "ContextVar de la narrativa del caso antes de dibujar, para conservar las traducciones aprobadas. "
                   "Parser, motor, ledger, Trace, scoring y persistencia no cambian."),
        "authorised_by": INSTRUCTION_2026_10_17_WORKSPACE_FRAGMENT,
        "affects": {"modules": ["app", "resuscitation_room"], "versions": {}},
        "clinical_relevance": "none",
        "tests": [
            "test_prephase1_workspace_fragment.py::test_active_encounter_is_one_named_fragment",
            "test_prephase1_workspace_fragment.py::test_send_callback_only_captures_and_relies_on_native_fragment_rerun",
            "test_prephase1_workspace_fragment.py::test_fragment_repeats_write_ahead_before_any_encounter_render",
            "test_prephase1_workspace_fragment.py::test_fragment_restores_case_narrative_context_before_rendering",
            "test_spanish_sentinel.py::test_a_spanish_encounter_shows_no_english[acs_48m_wellens]",
            "test_prephase1_workspace_fragment.py::test_submission_processing_is_extracted_from_the_render_tree",
            "test_prephase1_workspace_fragment.py::test_ordinary_send_finishes_and_renders_in_the_same_fragment_run",
            "test_prephase1_workspace_fragment.py::test_bedside_has_no_nested_streamlit_fragment",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-11-20-01",
        "date": "2026-11-20",
        "title": "Órdenes de infusión: un número sin unidades nunca se ejecuta como tasa",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("«Titrate norepinephrine to MAP 65» salía del lector como un ajuste a una tasa de 65 sin unidades, y el motor, que "
                   "completa la unidad que falta con la de la infusión en curso, lo ejecutaba como 65 mcg/min: la presión que el "
                   "residente buscaba se volvía una dosis. El lector, la completación y el motor están congelados (prueba del lector "
                   "congelado y digesto de la congelación de calibración de la Fase 2) y no se tocaron. La reparación se hace antes "
                   "del motor, en el paso por el turno: una orden de norepinefrina, dobutamina, epinefrina u orden por el rol que trae "
                   "una tasa sin unidades se retiene como pregunta, no ejecuta nada y su copia retenida no conserva el número, sea cual "
                   "sea el número (una PAM, una PA, una FC o un error). Una tasa con unidades, una suspensión y una orden sin número se "
                   "leen exactamente como antes. Nitroglicerina no se cubre (su unidad está en el nombre del campo y la reparación está "
                   "en el lector congelado). Sin cambio del lector, del motor, del espejo, de la sombra, de la fisiología ni de la autoridad."),
        "authorised_by": INSTRUCTION_2026_11_20_TARGET_ORDER,
        "affects": {"modules": ["order_pipeline", "language"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": [
            "test_phase3_target_order_boundary.py::test_t2_barrier_two_alone_an_infusion_order_with_a_number_and_no_units_is_held_and_nothing_runs",
            "test_phase3_target_order_boundary.py::test_t3_an_explicit_rate_with_units_runs_exactly_as_before",
            "test_phase3_target_order_boundary.py::test_t4_a_stop_is_never_held_whatever_number_is_beside_it",
            "test_phase3_target_order_boundary.py::test_t8_a_generated_corpus_of_targets_never_reaches_the_engine_as_a_rate_through_either_barrier",
            "test_phase3_target_order_boundary.py::test_t9_a_reply_that_only_gives_the_units_cannot_complete_the_held_order_into_a_dose",
            "test_phase3_target_order_boundary.py::test_t10_through_the_real_encounter_a_target_is_never_executed_as_a_rate",
            "test_phase3_target_order_boundary.py::test_t15_start_increase_decrease_stop_and_restart_by_explicit_rate_still_run_and_are_mirrored_as_before",
            "test_phase3_target_order_boundary.py::test_t19_the_spanish_message_is_the_approved_one_and_names_no_number",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-11-20-02",
        "date": "2026-11-20",
        "title": "Órdenes de infusión: un objetivo o una tasa incompleta nunca es una tasa, y se repara en el lector",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La corrección anterior (C-2026-11-20-01) contuvo el defecto antes del motor, pero el lector seguía entregando «titrate norepinephrine to MAP 65» como un ajuste a una tasa "
                   "de 65 sin unidades, y «titrate nitroglycerin to SBP 120» como 120 mcg/min (la unidad de nitroglicerina está en el nombre del campo, y ahí el segundo cerrojo no puede "
                   "distinguir un número suelto de una tasa). Se levanta, con alcance estricto y con un registro sucesor declarado, el congelamiento del lector (FD-TARGET-01): el lector "
                   "ya sólo lee una tasa de norepinefrina, epinefrina, dobutamina o nitroglicerina cuando viene escrita con su unidad; un número sin unidad de tasa y un cambio relativo sin "
                   "tasa son una pregunta que no lleva ningún número y que no ejecuta nada ni se queda en silencio; «reiniciar/reanudar» una de las cuatro infusiones es un inicio que "
                   "exige tasa explícita y nunca reutiliza la anterior (y un bolo o una dosis IM con ese verbo sigue sin leerse). El segundo cerrojo del paso por el turno se conserva como "
                   "defensa en profundidad. Efectos colaterales corregidos tras la revisión adversarial: el extractor de razonamiento ya no guarda la orden incompleta como modelo de "
                   "trabajo, la orden incompleta se registra una sola vez y como retenida (no «no entendida»), retiene lo que se escribió tras ella con «then», y un punto decimal no termina "
                   "la oración de la regla de secuencia. El lector anterior se reconstruye byte a byte (reader_succession) y todo digesto de la Fase 2 sigue recalculándose con él. Sin "
                   "cambio de fisiología, de tono, del acoplamiento con la bomba, del espejo, de la sombra, de la autoridad ni de clinical_core/."),
        "authorised_by": INSTRUCTION_2026_11_20_TARGET_SOURCE,
        "affects": {"modules": ["family_parser", "order_pipeline", "order_ledger", "pending_family_orders", "app", "language", "reader_succession"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": [
            "test_phase3_target_rate_source.py::test_s1_a_target_beside_norepinephrine_is_never_a_rate",
            "test_phase3_target_rate_source.py::test_s2_a_target_beside_any_modelled_vasoactive_infusion_is_never_a_rate",
            "test_phase3_target_rate_source.py::test_s2b_nitroglycerin_120_is_not_120_mcg_per_min",
            "test_phase3_target_rate_source.py::test_s3_an_explicit_rate_with_its_units_is_read_exactly_as_before",
            "test_phase3_target_rate_source.py::test_s4_an_incomplete_rate_command_is_an_incomplete_order_never_a_rate_and_never_a_no_op",
            "test_phase3_target_rate_source.py::test_s5_an_explicit_restart_is_a_start_with_its_explicit_rate",
            "test_phase3_target_rate_source.py::test_s6_every_other_order_is_read_exactly_as_the_historical_reader_read_it",
            "test_phase3_target_rate_source.py::test_s7_a_generated_corpus_never_turns_a_number_without_a_rate_unit_into_a_rate",
            "test_phase3_target_rate_source.py::test_s8_the_stored_working_model_never_swallows_an_incomplete_infusion_order",
            "test_phase3_target_rate_source.py::test_s8b_an_order_written_after_an_incomplete_infusion_order_with_then_waits_with_it",
            "test_phase3_target_rate_source.py::test_s8c_an_incomplete_infusion_order_is_recorded_once_and_as_held_not_as_not_understood",
            "test_phase3_target_rate_source.py::test_s8d_a_restart_of_a_one_shot_dose_is_not_read_as_a_start_of_that_dose",
            "test_phase3_target_order_boundary.py::test_t17_each_barrier_alone_stops_the_target_and_neither_one_lets_it_through_only_when_both_are_gone",
            "test_phase3_reader_succession.py::test_v1_the_reader_of_the_closure_is_rebuilt_from_the_live_file_byte_for_byte",
            "test_phase3_reader_succession.py::test_v5_every_phase_two_freeze_digest_recomputes_from_the_historical_reader_and_clinical_core_is_untouched",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-11-21-01",
        "date": "2026-11-21",
        "title": "Órdenes vasoactivas: una tasa y una suspensión pertenecen a un solo fármaco, la unidad se exige y la orden incompleta nunca se vuelve ejecutable",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("El ciclo anterior (C-2026-11-20-02) cerró «objetivo ≠ tasa» y declaró ocho conductas previas (L-1 a L-8, TD-161) que podían ejecutar una tasa equivocada o volver ejecutable una orden "
                   "incompleta. Se reprodujeron y se cerraron sólo ésas, con el congelamiento del lector levantado por segunda vez y con alcance estricto (FD-ORDER-01 a 11): un ajuste «de la infusión» en una "
                   "unidad que ninguna infusión vasoactiva corre ya no se ejecuta (L-1); la tasa que otro medicamento reclama en la misma pieza no se atribuye al vasoactivo y la pieza se pregunta entera, "
                   "sin heurística del número más cercano (L-2); una suspensión heredada de una lista, un vecino o una excepción no suspende un vasoactivo, sólo la que gobierna su nombre (L-3); el «/min» "
                   "de una tasa de un vasoactivo no es la duración de una orden diferida (L-4); «restart» y «continue … at 12» sin tasa con unidad son la pregunta aprobada de tasa incompleta (L-5, L-6); "
                   "la barrera del paso por el turno lee rate_mcg_min y exige el número escrito con su unidad en la cláusula del fármaco, de modo que cada barrera de la nitroglicerina protege sola (L-7); "
                   "la respuesta de sólo un número en la ruta heredada de la página nunca es una tasa ni toma la unidad de la infusión en curso (L-8). Las órdenes válidas se leen y ejecutan exactamente como "
                   "antes. El lector del cierre de la Fase 2 y el del primer sucesor se reconstruyen byte a byte desde el vivo (reader_succession) y todo digesto histórico se recalcula con el lector de su "
                   "época; ningún registro sellado se reescribió. Sin cambio de fisiología, de tono, del acoplamiento con la bomba, del espejo, de la sombra, de la autoridad ni de clinical_core/."),
        "authorised_by": INSTRUCTION_2026_11_21_ORDER_SAFETY,
        "affects": {"modules": ["family_parser", "order_pipeline", "time_semantics", "app", "reader_succession"], "versions": {}},
        "clinical_relevance": "clinical",
        "tests": [
            "test_phase3_order_safety_hardening.py::test_l1_an_adjustment_named_by_its_role_with_a_unit_no_vasoactive_runs_in_never_runs",
            "test_phase3_order_safety_hardening.py::test_l2_the_reader_never_gives_a_vasoactive_infusion_the_rate_of_another_medicine_in_the_same_piece",
            "test_phase3_order_safety_hardening.py::test_l2_in_the_real_encounter_nothing_runs_and_the_running_rate_does_not_move",
            "test_phase3_order_safety_hardening.py::test_l3_a_stop_is_never_given_to_a_vasoactive_infusion_by_a_list_a_neighbour_or_an_exception",
            "test_phase3_order_safety_hardening.py::test_l3_a_stop_that_is_written_for_the_drug_still_stops_it",
            "test_phase3_order_safety_hardening.py::test_l4_an_order_for_later_that_carries_a_rate_unit_is_a_plan_not_something_done_now",
            "test_phase3_order_safety_hardening.py::test_l5_a_restart_with_no_explicit_rate_is_the_approved_incomplete_rate_question",
            "test_phase3_order_safety_hardening.py::test_l6_a_continue_with_a_number_and_no_unit_is_incomplete_not_a_silent_continue",
            "test_phase3_order_safety_hardening.py::test_p3_479_the_whole_increase_restart_continue_matrix_in_the_real_encounter",
            "test_phase3_order_safety_hardening.py::test_l7_the_pipeline_alone_holds_what_the_historical_reader_gave_as_a_nitroglycerin_rate",
            "test_phase3_order_safety_hardening.py::test_l7_the_source_alone_holds_it_when_the_pipeline_barrier_is_removed",
            "test_phase3_order_safety_hardening.py::test_l8_the_legacy_page_asks_again_when_the_answer_to_what_rate_is_not_a_rate_with_its_unit",
            "test_phase3_order_safety_hardening.py::test_p3_482_a_valid_order_runs_with_no_numerical_drift_against_the_reader_of_the_first_successor",
            "test_phase3_order_safety_hardening.py::test_p3_482_and_against_the_reader_of_the_phase_two_closure_for_every_order_it_read",
        ],
        "preservation": None,
    },
    {
        "id": "C-2026-12-21-01",
        "date": "2026-12-21",
        "title": "La condición crítica «el digesto de la Fase 2 cambió» informaba la compuerta entera y no el digesto del cierre",
        "scope": {"level": "general"},
        "kind": "technical_defect",
        "reason": ("La batería de evidencia de la sombra calculaba la condición crítica de seguridad `phase2_digest_changed` como `not core_lineage_ok()`, que es la compuerta de linaje "
                   "ENTERA: sus cuatro condiciones juntas. Con el núcleo activo en CANDIDATO —el estado normal y autorizado de una enmienda abierta— la condición se encendía en los 34 "
                   "escenarios afirmando que el digesto del cierre de la Fase 2 había cambiado, mientras el veredicto de la MISMA corrida decía que no había cambiado: "
                   "`historical_closure_verifies` verdadero y el digesto en 22b90a6f…, con `active_core_certified` como única condición fallida. Una condición crítica de seguridad que "
                   "informa una causa demostrablemente falsa es peor que ninguna: manda a buscar una corrupción del cierre histórico que no ocurrió y tapa el estado real. Las cuatro "
                   "condiciones de la compuerta se informan ahora por separado: tres siguen siendo críticas de seguridad —el cierre no verifica, el núcleo activo no es miembro del linaje, "
                   "el árbol vivo no recomputa al digesto que el linaje declara—, y la cuarta, que el miembro activo todavía no esté certificado, pasa a ser un ESTADO declarado de la "
                   "corrida y no una violación: que la sombra se niegue a abrir el ensamble sobre un núcleo sin certificar es la compuerta funcionando. Ninguna garantía se pierde —lo que "
                   "antes encendía la condición por cualquiera de las cuatro causas hoy la enciende por las tres que son violaciones, y cada una se prueba por separado con su control "
                   "negativo— y la negativa del ensamble queda visible en cada escenario en vez de disfrazada. Sin cambio de fisiología, de autoridad, de puntuación ni de clinical_core/."),
        "authorised_by": INSTRUCTION_2026_12_21_AMENDMENT_5,
        "affects": {"modules": ["runtime_shadow_evidence"], "versions": {}},
        "clinical_relevance": "none",
        "tests": [
            "test_runtime_shadow_evidence.py::test_u4_no_safety_critical_condition_is_tripped_in_any_scenario",
            "test_runtime_shadow_evidence.py::test_u36_each_safety_check_can_actually_fail",
            "test_runtime_shadow_evidence.py::test_u37_in_the_candidate_window_only_the_ensemble_refuses_and_the_physiology_does_not_move",
        ],
    },
)


def by_id(correction_id):
    return next((entry for entry in CORRECTIONS if entry["id"] == correction_id), None)


def preserved_differences():
    """What the preservation test accepts, from the entries that declare it."""
    allowed = {"variant_fields": {}, "scripts": {}, "declarations": set()}
    for entry in CORRECTIONS:
        declared = entry.get("preservation")
        if not declared:
            continue
        for variant in declared.get("variants") or [declared["variant"]]:
            allowed["variant_fields"].setdefault(variant, set()).update(declared.get("variant_fields", ()))
            allowed["scripts"].setdefault(variant, set()).update(declared.get("scripts", ()))
            if declared.get("declaration") == "new_version":
                allowed["declarations"].add(variant)
    return allowed


def cosmetic_waivers():
    """Fingerprint changes declared cosmetic: the only ones a clinical review survives."""
    return [dict(change) for entry in CORRECTIONS if entry["clinical_relevance"] == "cosmetic"
            for change in entry.get("fingerprint_changes", ())]
