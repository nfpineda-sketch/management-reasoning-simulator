"""El registro compacto del cierre de la hemorragia digestiva: lo que los cuatro estudios midieron, reproducible.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase5_gi_closure_record.py``.

QUÉ ES. El primer registro de este cierre, añadido a `docs/revision/` **sin reescribir ninguno de los que ya
están**, y escrito bajo el contrato de registros históricos: bloque de procedencia, digesto de los datos de origen,
huella del código generador, sello, y **una entrada en el índice**. Lleva las cifras que el informe cita, para que
cualquiera pueda volver a derivarlas en vez de confiar en ellas.

CÓMO LLEGÓ A ESTA FORMA, porque importa. Las dos primeras representaciones que escribí en este ciclo eran JSON
corriente, sin procedencia, sin sello y fuera del índice. El invariante del índice las rechazó —`RECORD_IS_NOT_IN_THE_INDEX`—
y tenía razón: no eran registros del contrato. No se «corrigieron» ni se declararon sucesoras entre sí, porque una
sucesión entre dos archivos que nunca fueron registros habría sido una ficción: se reemplazaron por éste, que sí lo
es, antes de que ninguna persona las leyera y antes de que entraran a ningún índice.

QUÉ NO LLEVA. Las series minuto a minuto: están en los módulos y volver a copiarlas aquí sería tener dos versiones
de lo mismo. Lleva los agregados que una decisión necesita.

POR QUÉ UN REGISTRO Y NO SÓLO UN DOCUMENTO. Porque el contrato de versionado del repositorio es explícito: un
registro generado es inmutable y una representación nueva es un registro **sucesor**. Si el código de estos estudios
cambia, su digesto cambia y la prueba de reproducibilidad lo dice, en vez de que el documento envejezca en silencio.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
from typing import Any, Mapping

RECORD_ID = "GI_CLOSURE_V1"
RECORD_PATH = pathlib.Path("docs/revision/PHASE5_GI_CLOSURE.json")
LAYER_VERSION = "C-CLOSURE-RECORD-3"
GENERATED_ON = "2026-12-22"
CLINICALLY_APPROVED = False
DECISION_REFERENCE = "mandato del 2026-12-22, cierre progresivo de la hemorragia digestiva"

#: El código que produjo cada cifra. Su huella viaja dentro del registro, en el bloque de procedencia: si cambia,
#: el registro deja de ser el de ese código y el contrato pide un **sucesor**, no una corrección.
GENERATING_FILES = (
    "test_gi_oxygen_cascade.py",
    "test_gi_source_control_closure.py",
    "test_gi_consciousness_unification.py",
    "test_gi_full_regeneration.py",
    "test_gi_closure_record.py",
)


def body() -> dict:
    """Las cifras del cierre, agregadas. Nada se calcula aquí: cada una viene de su propio estudio."""
    import test_gi_consciousness_unification as cons
    import test_gi_full_regeneration as regen
    import test_gi_oxygen_cascade as ox
    import test_gi_source_control_closure as source

    rows = regen.coherences()
    return {
        "record_id": RECORD_ID, "layer_version": LAYER_VERSION, "clinically_approved": CLINICALLY_APPROVED,
        "decision_reference": DECISION_REFERENCE,

        "C-D3_oxygen_cascade": {
            case: {"separation": ox.separation(case, "untreated"),
                   "extraction_chain": {key: value for key, value in ox.extraction_chain(case).items()
                                        if key != "supply_ratio"},
                   "two_channels": ox.two_channels_of_one_exhaustion(case),
                   "lactate_band_walk": {"any_position_meets_both": ox.lactate_band_walk(case)["any_position_meets_both"],
                                         "committed_position": ox.lactate_band_walk(case)["committed_position"],
                                         "positions": [{"tau": row["lactate_clearance_tau_min"], "meets": row["meets"]}
                                                       for row in ox.lactate_band_walk(case)["positions"]]},
                   "flow_driven_alternative": ox.flow_driven_alternative(case)}
            for case in ox.CASES},
        "C-D6_source_control": {
            case: {"the_five_are_ordered": source.the_five_are_ordered(case),
                   "rebleeding_is_not_a_dead_end": source.rebleeding_is_not_a_dead_end(case),
                   "equivalent_to_the_published_four": source.equivalent_to_the_published_four(case)}
            for case in source.CASES},
        "C-D6_logistics": source.logistics_comparison(),
        "C-D6_gate": source.the_live_frontier_is_untouched(),
        "C-D4_consciousness": {
            case: {"three_readings": cons.the_three_readings_are_three(case),
                   "divergence_against_the_room": cons.divergence_against_the_room(case),
                   "under_vasopressor": cons.under_vasopressor(case)}
            for case in cons.CASES},
        "full_regeneration": {
            "trajectories": len(rows),
            "violations": sum(int(row["violations"]) for row in rows),
            "violations_as_the_inherited_reader_counts_them":
                sum(int(row["violations_as_the_inherited_reader_counts_them"]) for row in rows),
            "incoherent": [f"{row['case_id']} {row['path_id']}" for row in rows if not row["coherent"]],
            "what_moved": regen.what_moved(),
            "separation": {case: {variable: regen.separation(case, variable)
                                  for variable in ("hr", "respiratory_rate", "lactate", "crt_s", "spo2")}
                           for case in regen.CASES},
            "inherited_checks_that_said_nothing": regen.inherited_checks_that_said_nothing(rows),
            "integrity": regen.integrity(),
            "source_control_coherence": {
                "trajectories": len(regen.source_control_coherences()),
                "violations": sum(int(row["violations"]) for row in regen.source_control_coherences())}},
        "status": {name: dict(row) for name, row in regen.STATUS.items()},

        "not_claimed": ("no clinical calibration, no approved parameter, no authority, the twenty review screens are "
                        "not regenerated, no resident-visible change and no record of docs/revision/ is rewritten"),
    }


def generating_code() -> dict:
    """Las partes que nombran al código generador, tal como el contrato las pide: viajan dentro del registro."""
    return {name: _hr().file_sha256(name) for name in GENERATING_FILES}


def _hr():
    import historical_records
    return historical_records


def build() -> dict:
    """El registro **sellado** del contrato: el cuerpo, su procedencia y su sello.

    El contrato de registros históricos (`historical_records`) exige que todo `.json` de `docs/revision/` esté
    indexado y, si es de este contrato, que lleve un bloque de procedencia y su sello. Las dos primeras
    representaciones que escribí en este ciclo **no** lo cumplían —las escribí antes de leer esa exigencia, y el
    invariante del índice las rechazó, con razón—, así que no eran registros del contrato y no entraron al índice.
    Éste sí lo es.
    """
    hr = _hr()
    content = body()
    content["provenance"] = hr.provenance(record_id=RECORD_ID, generating_code=generating_code(),
                                          source_data=content["full_regeneration"], generated_on=GENERATED_ON)
    return hr.seal(content)


def write(path: str | pathlib.Path | None = None) -> str:
    """Escribe el registro sellado como el repositorio escribe los suyos. Nunca lo sobrescribe con otros bytes."""
    return _hr().write(pathlib.Path(path) if path is not None else RECORD_PATH, build())


def index_entry() -> dict:
    """La entrada del índice de este registro, para que el invariante del índice pueda verla."""
    return _hr().index_entry(RECORD_PATH, _hr().VERSIONED)


def stored() -> dict:
    """El registro tal como está almacenado."""
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    print(write())
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
