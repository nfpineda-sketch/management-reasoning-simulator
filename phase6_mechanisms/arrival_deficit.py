"""EL DÉFICIT DE VOLUMEN DE LLEGADA, COMO MECANISMO COMÚN (decisión docente del 2026-12-28, punto 6).

QUÉ AUTORIZÓ. «Activa experimentalmente el lector del déficit de volumen declarado. Debe ser un mecanismo común, no
una regla específica de trauma. Investiga su aplicación a GI mediante estados de llegada candidatos explícitos,
conservando los casos originales y sin adoptar magnitudes definitivas todavía.»

LA CASILLA QUE NADIE LEÍA. `clinical_core/state.py` dice de sí mismo, verbatim, sobre `reference_preload_fraction`:
«the arrival volume deficit is explicit; no mechanism reads it yet». La casilla existe desde `P2F-1`. Este módulo es
el lector, y es **común**: no pregunta de qué familia viene el caso.

POR QUÉ ES COMÚN Y NO UNA REGLA DE TRAUMA
------------------------------------------
`TD-558` construyó el lector leyendo `engine.trauma.arrival_deficit`, que es una ruta de **una** familia. Eso no es
un mecanismo común: es una regla de trauma con nombre de mecanismo. Aquí la forma es la que el núcleo ya exige para
cualquier parámetro no neutro:

  * el **mecanismo** es uno: una fracción de volumen que falta al llegar, y la inversa exacta de la cuenta que el
    núcleo hace sobre su propia curva de precarga. Ninguna familia tiene la suya;
  * la **declaración** es por caso, y viaja con **de dónde** salió. Las fuentes son las tres que el núcleo acepta
    (`approved_family_default`, `explicit_case`, `synthetic_probe`) y ninguna otra: una declaración sin fuente
    reconocida **falla cerrado**;
  * los **adaptadores de declaración** son lo único que sabe de familias: una función por familia que dice dónde
    mira su caso. Trauma mira `engine.trauma.arrival_deficit`; GI mira una **instantánea candidata explícita** que
    este módulo declara y que **no toca el caso original**. Añadir una familia es añadir un adaptador, no un
    mecanismo.

LOS CASOS ORIGINALES NO SE TOCAN
---------------------------------
La decisión lo pidió con esas palabras. `GI_CANDIDATE_ARRIVAL_STATES` es una tabla **de este módulo**: los dos casos
de GI del banco siguen byte por byte como están, `clinical_cases.py` no se edita, y un encuentro ordinario no ve
nada. Lo que la tabla declara son **estados de llegada candidatos**, con su fuente `synthetic_probe`, para poder
medir qué pasaría; ninguno está elegido ni aprobado.

NINGUNA MAGNITUD DEFINITIVA
----------------------------
`ML_EQ_PER_ML_LOST` sigue `PROVISIONAL` y los tres testigos de sensibilidad siguen sin elegir. Las fracciones de la
tabla de GI son **tres por caso**, no una, justamente para que no haya nada que confundir con una elección.

LO QUE NO HACE. No edita `clinical_core/`, no toca el lector de órdenes, no enciende nada por omisión, no escribe en
ninguna instantánea ni concesión, no alcanza ninguna pantalla y no concede ninguna autoridad.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Mapping


def _predecessor():
    """El módulo del que este mecanismo es la generalización. Se lee; sus magnitudes no se vuelven a declarar."""
    from phase6_mechanisms import haemorrhage
    return haemorrhage


#: RETIRO DE LA RESTATEMENT, 2026-12-31. Este módulo es la generalización de `phase6_mechanisms/haemorrhage.py`
#: —mismo interruptor, misma cuenta, misma inversa de la curva del núcleo— y al nacer **volvió a declarar** el
#: interruptor, la magnitud provisional y los tres testigos de sensibilidad que su predecesor ya declaraba. `TD-585`
#: habla de `ML_EQ_PER_ML_LOST` como de UNA magnitud provisional, y de una magnitud hay un número: dos declaraciones
#: del mismo número son andamiaje, porque el día que una decisión docente lo elija habría que acertarle a las dos y
#: nada delataría el olvido. Se LEEN del predecesor, con el mismo valor y por la misma dirección de dependencia que
#: este módulo ya tenía (`deficit_ml` ya leía su puente al motor heredado). Que no mueve ninguna cifra está medido
#: en `test_transitional_retirement.py` sobre los cuatro casos del banco que declaran su déficit.
SWITCH = _predecessor().SWITCH
STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"

#: Las tres fuentes que el núcleo acepta para un parámetro no neutro. Una declaración con cualquier otra falla.
ACCEPTED_SOURCES = ("approved_family_default", "explicit_case", "synthetic_probe")

#: Equivalencia de volumen por mililitro perdido. PROVISIONAL, de esta capa, **no elegida**: la sensibilidad se mide
#: con los tres testigos y ninguno está ratificado. LEÍDAS del predecesor desde el 2026-12-31, para que la magnitud
#: provisional de la que habla `TD-585` tenga una sola declaración en el árbol: ver el párrafo del interruptor.
ML_EQ_PER_ML_LOST = _predecessor().ML_EQ_PER_ML_LOST
SENSITIVITY_WITNESSES = _predecessor().SENSITIVITY_WITNESSES

#: Estados de llegada CANDIDATOS para la hemorragia digestiva (decisión docente del 2026-12-28, punto 6: «investiga
#: su aplicación a GI mediante estados de llegada candidatos explícitos, conservando los casos originales»).
#:
#: Son tres por caso a propósito. `TD-176` midió que los dos casos de GI **no declaran** severidad de llegada: su
#: déficit vale cero y por eso cuatro de las cinco variables del cuadro no se mueven. Estas fracciones son lo que
#: haría falta declarar para que se movieran, y **ninguna está elegida**. El caso del banco no cambia.
GI_CANDIDATE_ARRIVAL_STATES: dict = {
    "gi_bleed_57m": {"LOW": 0.10, "CENTER_REFERENCE": 0.18, "HIGH": 0.26},
    "gi_bleed_72f": {"LOW": 0.12, "CENTER_REFERENCE": 0.20, "HIGH": 0.28},
}
GI_CANDIDATE_SOURCE = "synthetic_probe"
GI_CANDIDATE_STATUS = "NOTHING_CHOSEN_NOTHING_APPROVED_THE_BANK_CASES_ARE_UNTOUCHED"

PROVENANCE = {
    "mechanism": "THE_EXACT_INVERSE_OF_THE_CORES_OWN_PRELOAD_CURVE_NOT_NEW_PHYSIOLOGY",
    "the_slot": "clinical_core/state.py: 'the arrival volume deficit is explicit; no mechanism reads it yet'",
    "common_or_family": "COMMON: the mechanism never asks which family the case came from",
    "what_knows_about_families": "ONLY_THE_DECLARATION_ADAPTERS_ONE_FUNCTION_EACH",
    "ml_eq_per_ml_lost": "PROVISIONAL_FROM_THIS_LAYER_NOT_CHOSEN",
    "gi_candidates": "SYNTHETIC_PROBE_FROM_THIS_LAYER_THE_BANK_CASES_ARE_NOT_EDITED",
    "core_edited": "NO",
}


class DeclarationRefused(ValueError):
    """Una declaración de déficit que esta capa no acepta como está escrita."""


# -- la declaración: qué declara un caso, y de dónde salió --------------------------------------------------------

def _trauma_declaration(case: Mapping) -> dict | None:
    """Trauma: el caso del banco lo declara él mismo, con número, desde `P2F-1`."""
    trauma = dict(dict(case or {}).get("engine") or {}).get("trauma") or {}
    fraccion = dict(trauma).get("arrival_deficit")
    if fraccion is None:
        return None
    return {"fraction": float(fraccion), "source": "explicit_case",
            "read_from": "engine.trauma.arrival_deficit"}


def _gi_declaration(case: Mapping, witness: str = "CENTER_REFERENCE") -> dict | None:
    """GI: el caso del banco **no** declara nada, y no se toca. Lo que se lee es la instantánea candidata."""
    case_id = str(dict(case or {}).get("id") or dict(case or {}).get("case_id") or "")
    candidatos = GI_CANDIDATE_ARRIVAL_STATES.get(case_id)
    if candidatos is None:
        return None
    if str(witness) not in candidatos:
        raise DeclarationRefused(f"{witness!r} no es un testigo de {case_id}: {sorted(candidatos)}")
    return {"fraction": float(candidatos[str(witness)]), "source": GI_CANDIDATE_SOURCE,
            "read_from": f"phase6_mechanisms.arrival_deficit.GI_CANDIDATE_ARRIVAL_STATES[{case_id!r}][{witness!r}]",
            "witness": str(witness), "the_bank_case_is_untouched": True}


#: Lo ÚNICO que sabe de familias. Una función por familia, y ninguna de ellas es el mecanismo.
DECLARATION_ADAPTERS: dict = {
    "trauma": _trauma_declaration,
    "gi_bleed": _gi_declaration,
}


def family_of(case: Mapping) -> str | None:
    """La familia de un caso, por el banco. No la adivina del identificador."""
    import clinical_cases
    case_id = str(dict(case or {}).get("id") or dict(case or {}).get("case_id") or "")
    for familia, datos in clinical_cases.FAMILIES.items():
        if any(str(v.get("id")) == case_id for v in datos.get("variants") or ()):
            return str(familia)
    return None


def declaration_of(case: Mapping, **kwargs: Any) -> dict | None:
    """Qué déficit de llegada declara este caso, con su fuente. `None` cuando no declara ninguno.

    Pasa por el adaptador de su familia y **nunca** por una ruta escrita aquí: así una familia nueva se incorpora
    con una función y el mecanismo no se entera.
    """
    familia = family_of(case)
    adaptador: Callable | None = DECLARATION_ADAPTERS.get(str(familia))
    if adaptador is None:
        return None
    dicho = adaptador(case, **kwargs) if kwargs else adaptador(case)
    if dicho is None:
        return None
    dicho = dict(dicho)
    if dicho.get("source") not in ACCEPTED_SOURCES:
        raise DeclarationRefused(
            f"{dicho.get('source')!r} no es una fuente que el núcleo acepte: {ACCEPTED_SOURCES}")
    if not 0.0 <= float(dicho["fraction"]) < 1.0:
        raise DeclarationRefused(f"un déficit de llegada de {dicho['fraction']!r} no es una fracción del volumen")
    return {**dicho, "family": familia, "switch": SWITCH, "status": STATUS}


def families_that_declare() -> dict:
    """Qué familias tienen adaptador y qué casos de cada una declaran algo hoy. Medición, no promesa."""
    import clinical_cases
    hallado = {}
    for familia in sorted(DECLARATION_ADAPTERS):
        datos = clinical_cases.FAMILIES.get(familia) or {}
        casos = {}
        for variante in datos.get("variants") or ():
            dicho = declaration_of(variante)
            if dicho is not None:
                casos[str(variante["id"])] = {"fraction": dicho["fraction"], "source": dicho["source"],
                                              "read_from": dicho["read_from"]}
        hallado[familia] = casos
    return hallado


# -- el mecanismo: la inversa exacta de la cuenta del núcleo -------------------------------------------------------

def deficit_ml(fraction: float, ml_eq_per_ml_lost: float = ML_EQ_PER_ML_LOST) -> float:
    """Los mililitros que faltan, desde la fracción del volumen sanguíneo que el motor heredado ya publica."""
    from phase6_mechanisms import haemorrhage
    return float(fraction) * haemorrhage._legacy().BLOOD_VOLUME_ML * float(ml_eq_per_ml_lost)


def reference_preload_fraction(arrival_preload: float, fraction: float, profile: Any,
                               ml_eq_per_ml_lost: float = ML_EQ_PER_ML_LOST) -> float:
    """La precarga que el paciente tendría **sin** el déficit declarado: lo que la casilla del núcleo pide.

    Es la inversa exacta de la curva que el propio núcleo usa para bajar la precarga con el volumen perdido. No hay
    fisiología nueva aquí: hay la misma cuenta leída al revés.
    """
    escala = float(getattr(profile, "preload_curve_scale_ml"))
    faltante = deficit_ml(fraction, ml_eq_per_ml_lost)
    referencia = 1.0 - (1.0 - float(arrival_preload)) * math.exp(-faltante / escala)
    return min(referencia, 1.0 - 1e-9)


def anchors_with_the_declared_deficit(anchors: Any, case: Mapping, profile: Any, *, enabled: bool = False,
                                      ml_eq_per_ml_lost: float = ML_EQ_PER_ML_LOST, **kwargs: Any) -> Any:
    """Las anclas con la casilla rellena, o **el mismo objeto** cuando el mecanismo está apagado.

    Apagado por omisión. Devolver el mismo objeto, y no una copia igual, es lo que hace que apagar sea
    comprobablemente no hacer nada.
    """
    if not enabled:
        return anchors
    dicho = declaration_of(case, **kwargs)
    if dicho is None:
        return anchors
    import dataclasses
    import clinical_core.derived as derived
    llegada = derived.arrival_preload(anchors, profile)
    # la casilla queda declarada CON SU FUENTE, que es lo que distingue un caso que lo escribe de una sonda de esta
    # capa: el núcleo guarda `declared` como campo -> fuente, y aquí la fuente es la que el adaptador devolvió
    declarado = dict(anchors.declared)
    declarado["reference_preload_fraction"] = dicho["source"]
    return dataclasses.replace(
        anchors,
        reference_preload_fraction=reference_preload_fraction(llegada, dicho["fraction"], profile,
                                                              ml_eq_per_ml_lost),
        declared=declarado)


def sensitivity(case: Mapping, profile: Any, arrival_preload: float, **kwargs: Any) -> dict:
    """La referencia bajo los tres testigos, y las dos invariancias que no dependen de ninguna magnitud."""
    dicho = declaration_of(case, **kwargs)
    if dicho is None:
        return {"declares": False, "witnesses": {}}
    valores = {testigo: reference_preload_fraction(arrival_preload, dicho["fraction"], profile, testigo)
               for testigo in SENSITIVITY_WITNESSES}
    ordenados = [valores[t] for t in sorted(valores)]
    return {"declares": True, "fraction": dicho["fraction"], "source": dicho["source"],
            "witnesses": valores,
            # más equivalencia por mililitro perdido es más déficit, y más déficit es más referencia
            "monotonic": all(a <= b for a, b in zip(ordenados, ordenados[1:])),
            # la referencia nunca queda por debajo de la precarga de llegada: faltar volumen no lo añade
            "all_above_arrival": all(v >= float(arrival_preload) for v in valores.values())}
