"""D1: los fenotipos compensatorios PRESERVED y BLUNTED como características individuales, con variante explícita.

EL DEFECTO que esto resuelve a medias, y hay que decir cuál mitad. La reserva cronotrópica de la Enmienda 4 no
resuelve la variabilidad individual: entre 20 y 75 /min mueve la llegada 7,1 /min, mientras la intensidad simpática
la mueve 21,9 y el bloqueo beta 17,6. La respuesta compensatoria es de SEIS palancas y hay que declararlas juntas.

LA CONDICIÓN QUE EL ENCARGO PUSO PRIMERO, y es la que ordena este módulo: **preservar las presentaciones originales
de los casos**. Si un fenotipo implica otra presentación, se crea una **variante explícita** en lugar de modificar
el caso original en silencio.

Y eso es exactamente lo que pasa, medido: el fenotipo de respuesta apagada llega a 104,95 /min, **19,05 por debajo**
de los 123,77 que el caso del varón de 57 años tiene escritos. No es un error que haya que corregir ajustando la
llegada: un paciente con la respuesta apagada **no puede** llegar a esa frecuencia, y clínicamente eso *es* el
fenómeno —la «estabilidad engañosa» del paciente betabloqueado—. Así que:

  * `PRESERVED` corre sobre el caso original, cuya presentación no se toca;
  * `BLUNTED` corre sobre una **variante de desarrollo declarada**, con su propio identificador y su propia
    frecuencia de llegada, y el caso original queda intacto y comprobadamente intacto.

DÓNDE VIVE LA VARIANTE. En esta capa de la Fase 3 y en ningún otro sitio: **no** se agrega a `clinical_cases.py`,
porque eso cambiaría lo que ve el residente, y este mandato no lo autoriza. Es una variante para medir, no para
desplegar.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad, ni un caso del banco.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

STUDY_ID = "GI_COMPENSATORY_PHENOTYPE_DEVELOPMENT_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
IN_THE_CASE_BANK = False
DECISION_REFERENCE = "encargo del 2026-12-20, D1"
#: Cuánto puede diferir la llegada de la escrita para que el fenotipo corra sobre el caso ORIGINAL. Es la tolerancia
#: que el propio repositorio ya declara para la llegada de GI (±5 /min, FD-E4), no una nueva.
PRESENTATION_TOLERANCE_BPM = 5.0

#: Las palancas del perfil y las del paciente, separadas porque viven en sitios distintos y no se mezclan.
PROFILE_LEVERS = ("hr_per_sympathetic_drive", "sympathetic_per_pressure_deficit", "debt_to_sympathetic_gain")
ANCHOR_LEVERS = ("chronotropic_reserve_bpm", "beta_blockade", "intrinsic_sinus_rate")

#: Los dos fenotipos, cada uno como el conjunto COMPLETO de palancas que lo define. Ninguna palanca sola lo produce.
PHENOTYPES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "PRESERVED": MappingProxyType({
        "means": "responde al déficit de presión y a la deuda acumulada, y la respuesta tiene margen para crecer",
        "profile": MappingProxyType({"hr_per_sympathetic_drive": 25.0, "sympathetic_per_pressure_deficit": 2.0,
                                     "debt_to_sympathetic_gain": 1.0 / 120.0}),
        "anchor": MappingProxyType({"chronotropic_reserve_bpm": 63.0, "beta_blockade": 0.0}),
    }),
    "BLUNTED": MappingProxyType({
        "means": "el mismo insulto produce mucha menos taquicardia: respuesta más débil, techo más bajo y freno "
                 "farmacológico. Es lo que «estabilidad engañosa» tiene que significar para valer la pena modelarla",
        "profile": MappingProxyType({"hr_per_sympathetic_drive": 10.0, "sympathetic_per_pressure_deficit": 0.5,
                                     "debt_to_sympathetic_gain": 1.0 / 120.0}),
        "anchor": MappingProxyType({"chronotropic_reserve_bpm": 30.0, "beta_blockade": 0.5}),
    }),
})

#: Las variantes de desarrollo: un fenotipo que no cabe en la presentación del caso original NO lo modifica, se
#: declara aparte. La frecuencia de llegada de cada variante es la que el fenotipo PRODUCE, medida, no una elegida.
VARIANT_SUFFIX = "_blunted_development_variant"
VARIANT_STATUS = "DEVELOPMENT_VARIANT_NOT_IN_THE_CASE_BANK"


class NotPartOfThisStudy(Exception):
    """Un fenotipo o un caso que este estudio no corre. Falla cerrado; nunca ajusta una presentación."""


def phenotype(name: str) -> dict:
    if name not in PHENOTYPES:
        raise NotPartOfThisStudy(f"{name!r} is not one of the two declared phenotypes: {list(PHENOTYPES)}")
    row = PHENOTYPES[name]
    return {"name": name, "means": row["means"], "profile": dict(row["profile"]), "anchor": dict(row["anchor"])}


def levers_of(name: str) -> dict:
    """Las seis palancas del fenotipo, juntas y nombradas, incluida la que el caso aporta."""
    row = phenotype(name)
    return {**row["profile"], **row["anchor"]}


def apply_to_profile(name: str, profile):
    """El perfil con las palancas de perfil del fenotipo. No toca ninguna otra cosa del perfil."""
    return dataclasses.replace(profile, **phenotype(name)["profile"])


def apply_to_anchors(name: str, anchors):
    """Las anclas con las palancas del paciente. ``beta_blockade`` es parámetro de caso y se declara como sonda."""
    row = phenotype(name)["anchor"]
    declared = {**dict(anchors.declared)}
    if row.get("beta_blockade"):
        declared["beta_blockade"] = "synthetic_probe"
    return dataclasses.replace(anchors, declared=declared, **row)


def variant_id(case_id: str, name: str) -> str:
    """El identificador explícito de la variante. Lleva el fenotipo en el nombre: nadie lo confunde con el caso."""
    if name == "PRESERVED":
        raise NotPartOfThisStudy("PRESERVED runs on the original case: it needs no variant")
    return f"{case_id}{VARIANT_SUFFIX}"


def statement() -> dict:
    return {"study": STUDY_ID, "clinically_approved": CLINICALLY_APPROVED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "in_the_case_bank": IN_THE_CASE_BANK, "decision_reference": DECISION_REFERENCE,
            "phenotypes": {name: phenotype(name) for name in PHENOTYPES},
            "presentation_tolerance_bpm": PRESENTATION_TOLERANCE_BPM,
            "variant_status": VARIANT_STATUS,
            "the_rule": ("a phenotype whose arrival rate falls outside the repository's own declared tolerance for "
                         "the authored arrival does NOT run on the original case: it runs on an explicitly named "
                         "development variant, and the original case is left untouched"),
            "not_claimed": ("no clinical calibration, no approved parameter, no authority, nothing registered reads "
                            "this module, no case is added to the bank and no resident-visible change")}
