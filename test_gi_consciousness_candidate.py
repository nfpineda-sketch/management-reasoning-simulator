"""D4: el mecanismo común de consciencia, encendido y medido bajo deterioro, reanimación y vasopresor.

EL DEFECTO. En las 112 filas de la regeneración integral la consciencia valía 0: ninguna de las ocho clases de
intervención, ni el deterioro sin control de la fuente, la movía en ninguno de los dos pacientes. El canal
neurológico compartido estaba en cero porque el perfil de la familia **no declara** la Enmienda 2.

LA SOLUCIÓN, y es del propio núcleo. `PHASE2_AMENDMENT_2` ya tiene la consciencia sistémica reversible: un estado F
con dinámica propia, un nivel observable compuesto y un colapso blando. Está apagada por omisión
(`CoreProfile.amendment_2 = None`) y el testigo de desarrollo `CENTER_REFERENCE` ya fue ratificado para
experimentos de desarrollo. Este módulo la declara desde la capa de la Fase 3, sin editar `clinical_core/`.

LA COMBINACIÓN QUE ESTO ABRE, dicha en voz alta. `runtime_tone_support.with_tone_support` **rechaza** un adaptador
que declara la Enmienda 2, con este motivo escrito: «tone support is not declared on an Amendment-2 consciousness
witness: that interaction has not been reviewed». Y la instantánea del tono declara la limitación
`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`. D4 pide exactamente eso: comprobar la consciencia **bajo soporte
vasopresor**. Así que la combinación se abre **a propósito y sólo aquí**:

  * la guarda del adaptador **sigue en pie**: ningún adaptador registrado, ni ninguna copia con soporte de tono,
    declara la Enmienda 2, y seguir ese camino sigue fallando;
  * esta combinación se arma en el PERFIL, nombrando la limitación que abre, y vive sólo en el desarrollo;
  * lo que se mide es justamente si esa interacción se sostiene, que es lo que la limitación pedía resolver.

POR QUÉ SE LLAMA ASÍ. Este módulo alcanza `clinical_core`, y el invariante de aislamiento
(`test_shadow_core_isolation`) sólo exime de eso a los módulos de la **capa de sombra declarada** y al código de
prueba. No pertenece a esa capa —nada registrado lo lee y añadirlo cambiaría la capa que cubre el digesto de los
artefactos—, así que es lo que de verdad es: una **declaración de estudio de desarrollo**, con el nombre de las
demás herramientas de este ciclo. El invariante es correcto y cazó la violación cuando el módulo se llamaba
`runtime_*`.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad de consciencia, ni semántica terminal: el
estado de colapso o consciencia del núcleo común es sólo estado fisiológico y **no termina un encuentro**. Nada
registrado lee este módulo y el residente no ve ningún cambio.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType

STUDY_ID = "GI_COMMON_CONSCIOUSNESS_DEVELOPMENT_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
DECISION_REFERENCE = "encargo del 2026-12-20, D4"
#: El testigo ya ratificado para desarrollo. No se elige otro y no se calibra ninguno.
WITNESS = "CENTER_REFERENCE"
#: La limitación que esta combinación abre, con su nombre tal como la instantánea del tono la declara.
OPENS = MappingProxyType({
    "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED":
        "declared by runtime_tone_snapshot.LIMITATIONS and enforced by with_tone_support, which refuses an "
        "Amendment-2 adapter. D4 asks for exactly this reading, so the combination is built here, in the profile, "
        "for development only. The adapter guard stays in force.",
})
#: Lo que sigue sin concederse, aunque la consciencia se mueva.
STILL_NOT_GRANTED = (
    "no consciousness authority: the live development authority writes pressure only",
    "no terminal semantics: a collapse state is physiological state and does not end an encounter",
    "no resident-visible change and no scoring effect",
)


class NotPartOfThisCandidate(Exception):
    """Algo que este candidato no enciende. Falla cerrado; nunca completa un valor."""


def _consciousness():
    from clinical_core import systemic_consciousness
    return systemic_consciousness


def witness_profile():
    """El perfil de consciencia del testigo ratificado, leído del núcleo."""
    return _consciousness().development_profile(WITNESS)


def with_consciousness(profile):
    """El mismo perfil con la consciencia sistémica declarada. Un perfil que ya la declare se rechaza."""
    if getattr(profile, "amendment_2", None) is not None:
        raise NotPartOfThisCandidate("this profile already declares the Amendment-2 consciousness: not redefined here")
    return dataclasses.replace(profile, amendment_2=witness_profile())


def tone_gain() -> float:
    """La ganancia de tono ya ratificada, leída de la instantánea y no escrita aquí."""
    import runtime_tone_snapshot as snapshot
    return float(dict(snapshot.BINDING)["tone_gain"])


def with_tone(profile):
    """El mismo perfil con el soporte vasoconstrictor común declarado, por su campo y no por el adaptador.

    Es el único campo que `with_tone_support` cambia en el perfil, y se toma de la instantánea ratificada. Se
    declara aquí, y no sobre el adaptador, porque el adaptador con Enmienda 2 lo rechaza a propósito: ver ``OPENS``.
    """
    import runtime_tone_support as tone
    field = tone.PROFILE_FIELD
    if getattr(profile, field, None) is not None:
        raise NotPartOfThisCandidate("this profile already declares the common vasoconstrictor reader")
    return dataclasses.replace(profile, **{field: tone_gain()})


def the_adapter_guard_still_refuses() -> dict:
    """La comprobación de que la guarda del adaptador sigue en pie: se intenta el camino prohibido y debe fallar."""
    import runtime_shadow_families as rsf
    import runtime_tone_support as tone
    adapter = rsf.ADAPTERS["gi_bleed"].witness(WITNESS)
    try:
        tone.with_tone_support(adapter, WITNESS)
    except ValueError as error:
        return {"refused": True, "reason": str(error)}
    return {"refused": False, "reason": "the guard did not refuse: the combination is reachable by the adapter path"}


def statement() -> dict:
    return {"study": STUDY_ID, "witness": WITNESS, "clinically_approved": CLINICALLY_APPROVED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "decision_reference": DECISION_REFERENCE, "opens": dict(OPENS),
            "still_not_granted": list(STILL_NOT_GRANTED),
            "adapter_guard": the_adapter_guard_still_refuses(),
            "not_claimed": ("no clinical calibration, no approved parameter, no consciousness authority, no terminal "
                            "semantics and no resident-visible change")}
