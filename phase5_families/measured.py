"""Las cuatro mediciones publicadas de esta etapa, reunidas, con su huella.

PARA QUÉ. Cada documento de esta etapa lleva una **huella de lo medido**. La huella no es decorativa: es el control de
que la cifra que el documento publica y la que el arnés produce son la misma. Si una medición cambia y el documento
no, la huella cambia y una prueba lo dice; si el documento cambia una cifra a mano, la huella no cuadra.

NO es un registro sellado. No se indexa en `HISTORICAL_RECORD_INDEX.json`, no es inmutable y no pretende serlo: es una
medición reproducible de una capa de desarrollo. Esta etapa **no añadió ningún registro sellado**, de modo que el
índice de registros históricos y el digesto de todas sus entradas quedan exactamente como estaban.
"""
from __future__ import annotations

from . import distributive as di
from . import edema_support as es
from . import fingerprint
from . import hypoglycaemia as hy
from . import opioid_prolonged as op

OPIOID = "opioid_prolonged_control_v1"
HYPOGLYCAEMIA = "hypoglycaemia_consolidation_v1"
EDEMA = "edema_niv_decongestion_v1"
DISTRIBUTIVE = "distributive_family_v1"
NAMES = (OPIOID, HYPOGLYCAEMIA, EDEMA, DISTRIBUTIVE)

#: Las huellas publicadas. Cada una la recalcula `test_phase5_measured.py`.
#:
#: La de la hipoglucemia se movió **una** vez dentro de este mismo ciclo y antes de publicarse nada: el valor anterior
#: era `585a1ada82ec0c841c57bca66eaf9e9b6d29105ee2bba806563494d798fd7fbd`, y el motivo es que la marca de provisional
#: prometía una **sensibilidad a los testigos** que la medición no incluía. Se añadió `witness_separation`, de modo que
#: la promesa y lo medido vuelven a ser lo mismo. Nada publicado se reescribió: el documento se escribió con la huella
#: nueva.
PUBLISHED = {
    OPIOID: "96181d07e6e1c31722419ae46a3108968fb529f28af26ff74038815f461cb5a7",
    HYPOGLYCAEMIA: "ef02709be45e0f5ad496daf897963318efc218587952189aabb2286f919892ed",
    EDEMA: "5feaaaa786152e52afb27b51d655d89c07df8a1298d1a6ee565f7d9de3ee4fda",
    DISTRIBUTIVE: "d53c534e92bfe40df9ab259171c99ed6e68f8b97dc3907fa4db8613ca608b39a",
}
#: Esta etapa no añade ningún registro sellado, y por tanto no mueve ninguna cifra sellada.
ADDS_A_SEALED_RECORD = False
MOVES_THE_HISTORICAL_INDEX = False


def opioid_payload() -> dict:
    return {case: op.fade(case) for case in ("opioid_35m", "opioid_67f")} | \
        {"order": op.reachable_from_an_order()}


def hypoglycaemia_payload() -> dict:
    return {"floor": {case: hy.floor_blocks_recovery(case) for case in hy.CASES},
            "rules": {case: hy.rule_separation(case) for case in hy.CASES},
            "sensitivity": {case: hy.witness_separation(case) for case in hy.CASES},
            "mappings": {name: {key: value
                                for key, value in hy.mapping_against_the_room(name).items() if key != "rows"}
                         for name in hy.MAPPING_CANDIDATES}}


def edema_payload() -> dict:
    return {"intersection": es.intersection(), "systolic": es.the_systolic(),
            "niv": es.observable_separation("niv"), "decongestion": es.observable_separation("diuretic"),
            "rr": es.the_respiratory_rate()}


def distributive_payload() -> dict:
    return {"choice": di.the_choice(), "pathways": di.pathways_moved(), "guard": di.guard_feasibility(),
            "paths": di.drug_path_comparison(), "untreated": di.the_untreated_course(),
            "coordinate": di.unset_coordinate_now_exercised(), "witnesses": di.witness_separation()}


BUILDERS = {OPIOID: opioid_payload, HYPOGLYCAEMIA: hypoglycaemia_payload, EDEMA: edema_payload,
            DISTRIBUTIVE: distributive_payload}


def measured(name: str) -> dict:
    if name not in BUILDERS:
        raise KeyError(f"las mediciones de esta etapa son {list(NAMES)}, no {name!r}")
    return BUILDERS[name]()


def fingerprints() -> dict:
    return {name: fingerprint(measured(name)) for name in NAMES}
