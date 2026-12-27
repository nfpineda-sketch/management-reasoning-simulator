"""FD-CURR4: la generación de casos candidatos SINTÉTICOS: narrativa, fisiología inicial, oportunidades, trayectorias.

EL ENCARGO (decisión docente del 2026-12-22): «**Autorizo la generación de nuevos casos candidatos sintéticos y el
desarrollo de su infraestructura, incluyendo narrativa, fisiología inicial, oportunidades clínicas y trayectorias
alternativas.** No autorices automáticamente casos para residentes, no utilices datos sensibles y no incurras en
gastos adicionales no aprobados.» Y la prohibición que ya regía y sigue rigiendo: «No diseñes casos cuya resolución
dependa de una única secuencia de respuestas predeterminadas.»

LO QUE CAMBIA RESPECTO DE LO QUE YA HABÍA. ``curricular_program.propose`` arma la especificación y se detiene;
``case_specification`` mide la distancia a un caso ejecutable; ``test_case_opportunity_blueprint_analysis`` mide si
el motor soporta lo que el caso necesitaría. Los tres se detenían **antes de escribir el caso**, porque escribirlo
«usa un modelo de lenguaje y no está autorizado». Esta línea escribe el caso y **no usa ningún modelo**: la
narrativa se compone, no se redacta.

SIN IA, Y ESO ES UNA PROPIEDAD MEDIDA, NO UNA PROMESA. Ninguna ruta de este módulo llama a un modelo, y una prueba
lo comprueba sobre el AST. La narrativa se compone de dos cosas y de nada más:

* **frases reusadas literalmente** de los casos de la MISMA familia que las personas docentes ya revisaron, cada
  una con el caso y el campo de donde salió -- así ninguna afirmación clínica nueva entra en el repositorio por
  aquí;
* **frases recompuestas** por plantillas declaradas en este módulo, que sólo tocan lo que no es una afirmación
  clínica: la edad, el sexo y el pronombre.

Lo que el generador compone de verdad es el PACIENTE -- una combinación nueva de material ya revisado -- y su
llegada. Cada elemento de la narrativa lleva su procedencia, y un elemento sin procedencia hace fallar la
construcción.

LA FISIOLOGÍA INICIAL, DENTRO DE LA ENVOLVENTE DE LA FAMILIA. Cada valor de llegada y cada laboratorio se
comprueban contra el rango que los casos de esa familia ya tienen (``arrival_envelope``, medido sobre el banco), y
cada uno dice si está **copiado** de un caso o **dentro del rango** y de cuál a cuál. Un valor fuera de la
envolvente **rechaza** la construcción (``PhysiologyOutsideTheEnvelope``): no se inventa un parámetro, se elige
dentro de lo que la familia ya muestra.

LAS OPORTUNIDADES, DERIVADAS DE UNA COMPETENCIA Y NO DECLARADAS. De la competencia salen los comportamientos que el
encuentro tendría que permitir mostrar y el campo del registro donde iría la evidencia de cada uno. La declaración
de oportunidad que el caso necesitaría se **propone**, con sus tres campos en el vocabulario del repositorio
(``observation_opportunities``) y tomados de las palabras de la propia competencia -- y queda
``PROPOSED_NOT_DECLARED``: declarar una oportunidad es una decisión docente caso por caso, y aquí no se toma
ninguna.

LAS TRAYECTORIAS ALTERNATIVAS, CORRIDAS DE VERDAD. Cada manejo se escribe como lo escribiría un residente y pasa
por el **lector real y congelado**, la tubería de órdenes de la página y el **motor heredado**, que es la única
autoridad en tiempo de ejecución. Lo que se mide es lo que el encuentro devolvió: las clases de orden que el lector
leyó y el curso observable minuto a minuto. De ahí sale la respuesta a la prohibición: **dos secuencias distintas
llevan al paciente al mismo sitio y una tercera, incompleta, se separa**, así que la resolución no depende de una
secuencia predeterminada.

LO QUE ESTE MÓDULO NUNCA HACE. No llama a ningún modelo. No registra el caso en ninguna parte: no entra en
``clinical_cases.FAMILIES``, ni en los candidatos de revisión, ni en el banco de evaluación, y ninguna pantalla
puede alcanzarlo. No declara ninguna oportunidad, no avanza ninguna etapa de ``case_pipeline``, no valida nada
clínicamente, no aprueba ningún marco, no puntúa y ``usable_with_residents`` es ``False`` en todo lo que devuelve.
No usa datos de ninguna persona real: el paciente es una combinación de material ya publicado de este repositorio.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
import re
from copy import deepcopy
from typing import Any, Mapping, Sequence

import curricular_registry as cr
import curricular_sources as cs
import test_curriculum_trajectories as ct

# `TD-505`: todo esto vive ahora en `synthetic_case_generator.py`, un módulo de PRODUCCIÓN, y se importa
# de ahí. La dependencia quedó invertida --el módulo de análisis importa al de producción y no al revés--,
# que es la condición que `TD-446` dejó escrita para poder volver a cablear la página de candidatos.
# Nada cambia para quien ya llamaba estos nombres: siguen estando aquí, y son los MISMOS objetos.
from synthetic_case_generator import (   # noqa: F401,E402
    ARRIVAL_CATEGORIES, ARRIVAL_NUMBERS, BODY_NUMBERS, CANDIDATE_CONFIGURATION, COHERENCE_CHECKS, COHERENCE_MEANING,
    COMORBIDITIES, CONSCIOUSNESS, COPIED, FORBIDDEN_IMPORTS, INSIDE_THE_RANGE, IncoherentComposition, LAB_NUMBERS,
    LATERALITY, MODULE_VERSION, NOT_APPROVED, NotAuthorized, PERSON, PRESENTATION_TEMPLATE, PRONOUN, PRONOUNS,
    PROPOSED_NOT_DECLARED, PROVENANCES, PhysiologyOutsideTheEnvelope, RECOMPOSED, REUSED_VERBATIM, ROOT,
    RUN_NOT_REVIEWED, SEED, SYNTHETIC_CANDIDATE, SingleSequenceRefused, SyntheticCaseError, VOICE, _PRESENTATION,
    _PRONOUN_WORDS, _SIDES, _family_comorbidities, _family_variants, _lab_values, _placed, _recompose_presentation,
    _require_authorized, _sentences_of, _sides_in, _variant_by_id_refuses, arrival_envelope, authorization,
    build_case, case_digest, coherence, initial_physiology, narrative, nothing_was_registered, opportunities,
)


# == 5 · las trayectorias alternativas, corridas de verdad ==========================================================
# `TD-509`: las trayectorias --`TRAJECTORIES`, `COURSE_FIELDS`, el encuentro sintético, la sustitución y sus
# tres comprobaciones-- se mudaron también a `synthetic_case_generator.py`, el módulo de producción, para que
# la página de revisión de candidatos pueda mostrar el curso y no sólo la forma. Mismos objetos, como antes.
from synthetic_case_generator import (   # noqa: F401,E402
    COURSE_FIELDS, SyntheticEncounter, TRAJECTORIES, _anchor_state, _substitute, deterministic_and_free,
    generated_candidate, not_a_single_sequence, run_trajectory, substitution_is_faithful,
)




def report(*, run: bool = True) -> dict:
    """Todo lo de esta línea en una llamada, sobre el programa de referencia."""
    return {**generated_candidate(run=run),
            "schema": "synthetic_case_generation_report_v1",
            "arrival_envelope": arrival_envelope(CANDIDATE_CONFIGURATION["family"]),
            "trajectories_declared": {key: {name: item["short"] for name, item in value.items()}
                                      for key, value in TRAJECTORIES.items()},
            "stages_advanced": [], "cases_registered": [], "opportunities_declared": [],
            "deterministic": {"model_calls": 0, "random": False, "clock": False, "network_calls": 0}}
