"""FD-MANDATE-06: the worked example of a clinical management trace, as a sealed record.

WHAT IT IS. One REAL development encounter (the GI development encounter of ``gi_bleed_57m``, run on the real
encounter page under the norepinephrine development grant), its deterministic record, the same record read from
TWO independent curricular frameworks, and the record rendered as text a person can read without a model call.

WHAT IT IS FOR. A reader who has never seen this layer can hold one file and check every claim made for it: that
the record is a pure function of the encounter's own events, that it attributes nothing the resident did not
express, that the two expectations are separate fields, and that two curricula read the SAME record.

HOW IT IS BUILT. The encounter's events are an input capture (``test_data/clinical_trace_example_events.json``),
kept verbatim and digested here; this module reads them, builds the record and seals it under the historical
record contract (FD-RECORD-01..04), so a later representation is a SUCCESSOR record and nothing is edited in
place. No language model takes part at any point, and no part of the encounter is re-run to rebuild it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import clinical_trace as ct
import curricular_view as cv
import historical_records as hr

ROOT = Path(__file__).resolve().parent
EVENTS_PATH = ROOT / "test_data" / "clinical_trace_example_events.json"
#: The FIRST representation of this example, published on 2026-12-18 (`fc48e2e`). It stays where it is, byte for
#: byte: a generated record is not edited in place (FD-RECORD-01..04).
#: 2026-12-27, consolidacion: la linea `clinical-encounter-v0.13` y la linea phase-5 acunaron EN PARALELO dos
#: representaciones distintas con el mismo nombre, SUCCESSOR_3. La cadena de arriba es la de v0.13, que llego
#: primero (20 dic) y siguio hasta SUCCESSOR_4; la gemela de phase-5 (21 dic) se conserva byte a byte en
#: `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json`, fuera del indice y fuera de la cadena.
#: Ninguna de las dos se reescribio. Cual de las dos historias es la que vale es una decision docente.
#: PHASE2_AMENDMENT_5 (2026-12-21): la CADENA entera, de la primera representacion a la vigente. Cada una nombra la
#: inmediatamente anterior y ninguna se edita; el contrato de versionado (FD-RECORD-01..04) dice que una
#: representacion nueva es un registro SUCESOR, no una correccion. Publicar otra representacion es anadir UNA linea
#: aqui: ni el constructor ni las pruebas nombran un numero de sucesor, asi que no vuelve a costar una edicion por
#: archivo. Cada fila es `(archivo, record_id, fecha, por que nacio)`.
CHAIN = (
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_V1", "2026-12-18",
     "la primera representacion, publicada en fc48e2e: no sucede a ninguna"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_1", "2026-12-19",
     "el registro gano el digesto de los eventos que leyo (FD-CT-13)"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_2.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_2", "2026-12-19",
     "la capa de lectura gano la guarda que rehusa un curriculo sin verificar (FD-CT-21)"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3", "2026-12-20",
     "el registro gano el CONTEXTO que trajo el encuentro: las dos capacidades curriculares cableadas el 2026-12-20"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_4.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_4", "2026-12-20",
     "la capa de lectura dejo de tragarse una limitacion escrita como texto: un paso que DECIDIO el simulador se leia "
     "como un paso donde no ocurrio nada automatico"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_5.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_5", "2026-12-27",
     "la consolidacion de las dos lineas cambio ESTE archivo --gano la nota de la colision gemela de TD-492-- y el "
     "archivo entra en la huella del codigo generador, asi que la representacion cambio sin que cambiara una sola "
     "palabra de lo que el registro DICE: se midio, y las tres unicas claves distintas respecto de SUCCESSOR_4 son el "
     "digesto de este archivo, la huella del codigo generador y el digesto del registro. El contrato pide un sucesor "
     "tambien aqui: una representacion se liga a SU codigo, y corregir la anterior seria reescribir historia"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_6.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_6", "2026-12-28",
     "el lector paso a la version CT-2: el encuadre autorizado del encuentro --la impresion de la entrega que seis "
     "casos del banco anexan a la presentacion-- llega ahora al registro con procedencia AUTHORED. ESTE ejemplo no "
     "gana la frase, porque su caso no es uno de los seis, asi que lo unico que dice distinto es su propia version; "
     "el contrato pide un sucesor igual, porque una representacion se liga a SU lector y corregir la anterior seria "
     "reescribir historia. La representacion anterior sigue byte por byte bajo CT-1"),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7", "2026-12-28",
     "el lector paso a la version CT-3: el contexto de caso reciente del desafio R2-03 tambien llega al "
     "registro, recuperado del catalogo por el challenge_id que el intento ya guarda. ESTE ejemplo no gana la "
     "frase, porque su desafio no es R2-03; la representacion cambia igual porque la version del lector es "
     "parte de lo que el registro dice de si mismo, y el contrato de versionado manda un sucesor, no una "
     "correccion."),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_8.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_8", "2026-12-28",
     "el lector paso a la version CT-4: el registro lleva ahora, en una ranura propia de cada paso "
     "(`framing_use`), el USO que el residente hizo del encuadre que el encuentro le entrego, APARTE del material, "
     "que sigue en `context`. El material es de otro clinico y viaja con procedencia AUTHORED; la respuesta es del "
     "residente y viaja con la suya. No hay ninguna ruta que las junte, porque juntarlas seria dar por observado un "
     "razonamiento desde un texto que el residente no escribio. ESTE ejemplo no gana ninguna respuesta, porque su "
     "encuentro no ofrecio la casilla: sus dos elementos rinden UNKNOWN, que NO es una omision del residente sino "
     "que no hubo oportunidad. La representacion cambia igual porque la version del lector es parte de lo que el "
     "registro dice de si mismo, y el contrato de versionado manda un sucesor, no una correccion. Las ocho "
     "representaciones anteriores siguen byte por byte bajo su propia version."),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_9.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_9", "2026-12-29",
     "se reparo en `clinical_trace.py` un DEFECTO de `CT-4`: `_framing_use` nombraba una procedencia `STATED` que ese "
     "modulo no define --su vocabulario es `PROVENANCE`, y la palabra para lo que el residente escribio o contesto es "
     "`RESIDENT_EXPRESSED`--, de modo que la UNICA rama capaz de llevar las palabras del residente levantaba "
     "`NameError` y tumbaba el lector entero. El registro no decia nada distinto mientras nadie contestara la "
     "casilla, que es por lo que ninguna representacion anterior llego a esa rama y ninguna cambia: ESTE ejemplo "
     "tampoco gana ninguna respuesta, porque su encuentro no ofrecio la casilla y sus dos elementos siguen en "
     "UNKNOWN. La representacion cambia porque el digesto de `clinical_trace.py` es parte de lo que el registro dice "
     "de si mismo, y el contrato de versionado manda un sucesor, no una correccion. Las nueve representaciones "
     "anteriores siguen byte por byte bajo su propio codigo."),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_10.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_10",
     "2026-12-30",
     "el lector paso a la version CT-5: las TRES capturas del encuentro llegan ahora al registro, cada una en su "
     "ranura (`observed_by_resident`, `non_intervention`, `framing_use`), leidas donde el encuentro las escribe. "
     "`TD-837` habia medido, LEYENDO el registro, que ninguna llegaba: dos no tenian lector y la tercera pedia una "
     "clave de contexto que ningun modulo de produccion entregaba. No se anadio ninguna casilla, ninguna pregunta ni "
     "ningun campo al encuentro: lo que faltaba era el lector. ESTE ejemplo no gana ni una palabra de residente, "
     "porque su encuentro no ofrecio ninguna de las tres casillas --las tres compuertas estan apagadas por omision y "
     "la de no-intervencion no esta cableada a ninguna pantalla--, asi que sus ranuras rinden UNKNOWN, que NO es una "
     "omision sino que no hubo oportunidad. Lo que SI gana el registro es la leyenda de las capturas y, en cada paso, "
     "las tres ranuras vacias con su procedencia, de modo que un lector ve que el campo existe y por que esta vacio. "
     "La representacion cambia porque la version del lector es parte de lo que el registro dice de si mismo, y el "
     "contrato de versionado manda un sucesor, no una correccion. Las diez representaciones anteriores siguen byte "
     "por byte bajo su propia version."),
    ("CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_11.json", "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_11",
     "2026-12-30",
     "la capa de lectura curricular dejo FUERA cuatro rutas de las capturas nuevas que no son evidencia de nadie: "
     "el texto de la pregunta de dos de ellas, la leyenda fija de lo que la casilla de no-intervencion NO significa, "
     "y el campo que dice que lectura ajena sustituye la retrospectiva. Un criterio que nombrara una de esas cuatro "
     "quedaria OBSERVED por una constante que siempre esta, que es justo la degeneracion que `TD-250` prohibe. Lo "
     "que el residente escribio, el minuto en que lo escribio y a que decision se refiere siguen disponibles: lo que "
     "se retira es metadato, no una palabra de nadie. ESTE ejemplo no cambia ni un valor --su encuentro no ofrecio "
     "ninguna de las tres casillas-- y la representacion cambia porque el digesto de `curricular_view.py` es parte "
     "de lo que el registro dice de si mismo. El contrato de versionado manda un sucesor, no una correccion: las "
     "once representaciones anteriores siguen byte por byte bajo su propio codigo."),
)
#: La cadena resuelta a rutas, en el mismo orden.
RECORDS = tuple((ROOT / "docs" / "revision" / name, record_id) for name, record_id, _, _ in CHAIN)
FIRST_RECORD_PATH, FIRST_RECORD_ID = RECORDS[0]
#: La representacion inmediatamente anterior a la vigente.
PREVIOUS_RECORD_PATH, PREVIOUS_RECORD_ID = RECORDS[-2]
#: La representacion EN VIGOR.
RECORD_PATH, RECORD_ID = RECORDS[-1]
GENERATED_ON = CHAIN[-1][2]

#: Everything whose content decides what this record says. ``reasoning_provenance`` is here because the record
#: carries its words and its legend; ``historical_records`` because it decides the shape of the seal; and
#: ``trace_phase0`` because the record reads what a resident could see through ITS list of visible fields. Leaving
#: one of them out would let the record change while its fingerprint stood still -- and the contract would then
#: read the difference as an edited record instead of as different code.
GENERATING_FILES = ("clinical_trace.py", "curricular_view.py", "clinical_trace_example.py",
                    "development_management_trace.py", "reasoning_provenance.py", "historical_records.py",
                    "trace_phase0.py")

#: What the encounter declared about itself. Recorded as given: this layer identifies no case on its own.
ENCOUNTER = {"case_id": "gi_bleed_57m", "setting": "development encounter, faculty review environment"}

#: The sentences the GI development model already publishes, and no other. A profile is a READING, never a
#: judgment, and these are the ratified ones (``development_management_trace.EXPECTED``).
PROFILE_ID = "GI_DEVELOPMENT_MODEL_V1"
#: Words a MODEL-DERIVED reading of this encounter may never contain (the development boundary of FD-MTRACE-05:
#: it never means the patient is cured, the bleeding stopped, the management complete or discharge safe).
FORBIDDEN_CLAIMS = ("bleeding stopped", "resuscitation complete", "patient cured", "safe for discharge",
                    "management complete")


def profile() -> ct.Profile:
    """One specialty plugged into the generic record. ``key_of`` reads the LEDGER's own canonical form, because
    this model represents starting and stopping an infusion differently; it never reads the resident."""
    import development_management_trace as dmt

    def key_of(order: Mapping) -> str | None:
        if order.get("class") != "norepinephrine":
            return None
        parts = str(order.get("order") or "").split()
        return ("NE_" + parts[1].upper()) if len(parts) > 1 else None

    return ct.Profile(id=PROFILE_ID, expected_effects=dict(dmt.EXPECTED), key_of=key_of,
                      forbidden_claims=FORBIDDEN_CLAIMS)


def generating_code() -> dict:
    return {name: hr.file_sha256(ROOT / name) for name in GENERATING_FILES}


def events() -> list:
    """The encounter's own events, as they were captured. Never regenerated: re-running the page would be another
    encounter, with other submission identifiers, and this example would no longer be reproducible."""
    return list(json.loads(EVENTS_PATH.read_text(encoding="utf-8"))["events"])


def build() -> dict:
    """The sealed record. A pure function of the captured events and of the code named in its provenance."""
    captured = events()
    reading = profile()
    trace = ct.read(captured, encounter=ENCOUNTER, profile=reading)
    problems = ct.problems(trace) + ct.claim_problems(trace, reading)
    if problems:
        raise ValueError(f"the example does not read: {problems}")
    views = cv.readings(trace, cv.FRAMEWORKS)
    body: dict[str, Any] = {
        "record_id": RECORD_ID,
        "what_it_is": ("One real development encounter, its deterministic record, the same record read from two "
                       "independent curricular frameworks, and the record as readable text. Nothing here is an "
                       "assessment: no competency is named, no conduct is judged and nothing is scored."),
        "how_to_reproduce": ("clinical_trace_example.build(): read the captured events with clinical_trace.read("
                             "events, encounter=ENCOUNTER, profile=profile()), then curricular_view.readings("
                             "trace, curricular_view.FRAMEWORKS). No encounter is re-run and no model is called."),
        "encounter": dict(ENCOUNTER),
        "profile": {"id": reading.id, "expected_effects_from": "development_management_trace.EXPECTED",
                    "forbidden_claims": list(FORBIDDEN_CLAIMS)},
        "events_capture": {"path": str(EVENTS_PATH.relative_to(ROOT)), "sha256": hr.file_sha256(EVENTS_PATH),
                           "turns": len(captured)},
        "representation": ct.representation(trace),
        "trace": json.loads(ct.canonical(trace)),
        "views": json.loads(json.dumps(views, sort_keys=True)),
        "rendering": ct.render(trace),
        "layer_versions": {"clinical_trace": ct.VERSION, "curricular_view": cv.VERSION},
    }
    # The record immediately before this one in the chain, with that file's digest.
    before = PREVIOUS_RECORD_PATH if PREVIOUS_RECORD_PATH != RECORD_PATH else FIRST_RECORD_PATH
    supersedes = ({"record": before.name, "file_sha256": hr.file_sha256(before)}
                  if before != RECORD_PATH and before.exists() else None)
    body["provenance"] = hr.provenance(record_id=RECORD_ID, generating_code=generating_code(),
                                       generated_on=GENERATED_ON,
                                       source_data={"events_sha256": hr.file_sha256(EVENTS_PATH),
                                                    "encounter": dict(ENCOUNTER), "profile": reading.id,
                                                    "frameworks": [item.id for item in cv.FRAMEWORKS]},
                                       supersedes=supersedes)
    return hr.seal(body)


def write_all() -> dict:
    return {str(RECORD_PATH.relative_to(ROOT)): hr.write(RECORD_PATH, build())}


def reproduce() -> dict:
    return build()
