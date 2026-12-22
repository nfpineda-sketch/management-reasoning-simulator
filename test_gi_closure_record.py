"""El registro compacto del cierre de la hemorragia digestiva: lo que los cuatro estudios midieron, reproducible.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase5_gi_closure_record.py``.

QUÉ ES. Un registro **sucesor de nada**: es el primero de este cierre, y se añade a `docs/revision/` sin reescribir
ninguno de los que ya están. Lleva las cifras que el informe cita y los digestos del código que las produjo, para
que cualquiera pueda volver a derivarlas en vez de confiar en ellas.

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

#: La PRIMERA representación, que se queda donde está, byte por byte. No se corrige: se nombra.
FIRST_ID = "GI_CLOSURE_V1"
FIRST_PATH = pathlib.Path("docs/revision/PHASE5_GI_CLOSURE.json")
#: La vigente. Es un registro SUCESOR y no una corrección: el contrato de versionado del repositorio dice que un
#: registro generado es inmutable y que una representación nueva es un sucesor que nombra a la anterior
#: (`docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md`). Se generó el mismo día y **antes de cualquier revisión humana**,
#: porque la comprobación de integridad del conjunto —qué clases producen el mismo curso y si el paso que su nombre
#: promete llegó a ocurrir— se añadió después de publicar la primera, y con ella cambió el digesto de su código
#: generador. La primera sigue siendo exactamente lo que su código producía.
RECORD_ID = "GI_CLOSURE_V1_SUCCESSOR_1"
RECORD_PATH = pathlib.Path("docs/revision/PHASE5_GI_CLOSURE_SUCCESSOR_1.json")
SUPERSEDES = FIRST_ID
LAYER_VERSION = "C-CLOSURE-RECORD-2"
CLINICALLY_APPROVED = False
DECISION_REFERENCE = "mandato del 2026-12-22, cierre progresivo de la hemorragia digestiva"

#: El código que produjo cada cifra. Su digesto viaja en el registro: si cambia, el registro deja de ser el de ese código.
GENERATING_FILES = (
    "test_gi_oxygen_cascade.py",
    "test_gi_source_control_closure.py",
    "test_gi_consciousness_unification.py",
    "test_gi_full_regeneration.py",
    "test_gi_closure_record.py",
)


def digests() -> dict:
    """El sha256 de cada fuente generadora, tal como está en el árbol."""
    out = {}
    for name in GENERATING_FILES:
        path = pathlib.Path(name)
        out[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return out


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
        "supersedes": {
            "record_id": SUPERSEDES, "path": str(FIRST_PATH),
            "sha256": (hashlib.sha256(FIRST_PATH.read_bytes()).hexdigest() if FIRST_PATH.exists() else None),
            "why": ("the first representation stays byte for byte: the integrity check of the set -- which classes "
                    "produce the same course, and whether the step a class's name promises happened -- was added "
                    "after it was published, which changed the digest of its generating code"),
            "nothing_clinical_moved": ("no trajectory, no magnitude and no verdict changed between the two: the "
                                       "successor adds the integrity section and the source-control coherence")},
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
        "generating_files": dict(digests()),
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, the twenty review screens are "
                        "not regenerated, no resident-visible change and no record of docs/revision/ is rewritten"),
    }


def write(path: pathlib.Path | None = None) -> pathlib.Path:          # pragma: no cover - the tool's own writer
    """Escribe el registro. **Nunca sobrescribe** uno existente con contenido distinto: un registro es inmutable."""
    target = pathlib.Path(path) if path is not None else RECORD_PATH
    content = json.dumps(body(), indent=1, sort_keys=True, default=str) + "\n"
    if target.exists() and target.read_text(encoding="utf-8") != content:
        raise RuntimeError(f"{target} already exists with different content: a record is immutable, write a successor")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def stored() -> dict:
    """El registro tal como está almacenado."""
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    print(write())
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
