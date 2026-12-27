"""El anclaje del banco, leído una vez por la regla certificada y **sellado** (`TD-501`).

POR QUÉ EXISTE. `TD-493` cortó el camino de la aplicación al núcleo común: la pantalla del taller ya no importa
`phase5_families`, porque hacerlo cableaba un paquete de **sólo desarrollo** a producción y alcanzaba
`clinical_core` fuera de sus dos cruces declarados. El corte era correcto, pero se llevó algo que la persona
docente sí leía: **si la regla certificada del arribo ancla esa plantilla, y si no, por qué no**.

CÓMO VUELVE SIN DESHACER EL CORTE. El veredicto de una plantilla es una función de **datos fijos**: el arribo que
el caso declara en el banco y la regla del arribo. No depende del borrador que la persona docente componga. Así
que se calcula **aquí**, en el arnés de desarrollo que sí puede leer el núcleo, y se **sella** como un registro
más del repositorio. La pantalla lee el registro, que es JSON, y sigue sin importar el núcleo ni este paquete.

LO QUE NO ES. No es una autoridad ni una compuerta: no concede nada, no cambia la fisiología y no cambia lo que ve
un residente. Es una **lectura fechada**, y la pantalla lo dice con esas palabras: lo que la regla dijo el día que
se selló, no una lectura viva. Si la regla cambiara, la prueba que lo recalcula se pondría roja, que es
exactamente lo que debe pasar.
"""
from __future__ import annotations

from pathlib import Path

import historical_records as hr

from . import arrival

#: El registro sellado. Lo lee `case_workshop_anchoring.py`, que no importa este paquete ni el núcleo.
RECORD_PATH = hr.ROOT / "docs/revision/CASE_WORKSHOP_ANCHORING.json"
RECORD_ID = "CASE_WORKSHOP_ANCHORING_V1"
GENERATED_ON = "2026-12-27"
#: Los archivos de los que el veredicto depende. El del banco va aparte, en `source_data`, porque es el dato.
GENERATING_FILES = ("phase5_families/workshop_anchoring.py", "phase5_families/arrival.py")


def generating_code() -> dict:
    return {name: hr.file_sha256(hr.ROOT / name) for name in GENERATING_FILES}


def verdicts() -> dict:
    """El veredicto de cada variante del banco, por familia y por identificador. Enumera; no elige ninguna."""
    import clinical_cases
    out: dict[str, dict] = {}
    for family in sorted(clinical_cases.FAMILIES):
        variants = (clinical_cases.FAMILIES[family] or {}).get("variants") or ()
        if not variants:
            continue
        out[family] = {}
        for variant in sorted(variants, key=lambda item: str(item["id"])):
            case_id = str(variant["id"])
            why = [str(item) for item in arrival.refusals(family, case_id)]
            out[family][case_id] = {"anchors": why == [], "why_it_would_not_anchor": why}
    return out


def build() -> dict:
    """El registro sellado. Función pura del banco y de la regla certificada del arribo."""
    import clinical_cases
    read = verdicts()
    cuenta = sum(len(cases) for cases in read.values())
    body = {
        "record_id": RECORD_ID,
        "what_it_is": ("What the certified arrival rule says about every variant in the case bank, read once on "
                       "the date in this record's provenance. It is a dated reading, not a live one, and it "
                       "grants nothing: no authority, no physiology change, nothing a resident sees."),
        "how_to_reproduce": ("phase5_families.workshop_anchoring.build(), from the development harness. The "
                             "screen never runs this: it reads this file."),
        "why_it_is_sealed": ("TD-493 cut the path from the application to the common core. The verdict is a "
                             "function of fixed data --the arrival the case declares and the rule-- so it is "
                             "computed here, where the core may be read, and read there as a record."),
        "families": read,
        "counts": {"families": len(read), "variants": cuenta,
                   "anchored": sum(1 for cases in read.values() for item in cases.values() if item["anchors"]),
                   "not_anchored": sum(1 for cases in read.values() for item in cases.values()
                                       if not item["anchors"])},
    }
    body["provenance"] = hr.provenance(
        record_id=RECORD_ID, generating_code=generating_code(), generated_on=GENERATED_ON,
        source_data={"case_bank_sha256": hr.file_sha256(hr.ROOT / "clinical_cases.py"), "variants": cuenta,
                     "families": sorted(read)})
    return hr.seal(body)


def write_all() -> dict:
    return {str(Path(RECORD_PATH).relative_to(hr.ROOT)): hr.write(RECORD_PATH, build())}


def reproduce() -> dict:
    return build()
