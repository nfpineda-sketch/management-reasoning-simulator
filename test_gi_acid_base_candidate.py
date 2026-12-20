"""D2: la vía ácido-base del núcleo, encendida para el desarrollo de la hemorragia digestiva.

EL DEFECTO. La frecuencia respiratoria subía de 26 a 36,5 porque el impulso respiratorio era función del LACTATO:
``respiratory_quotient`` sin declarar, mecánica apagada, sin lector de distrés. El término ventilatorio quedaba
constante todo el encuentro y el ascenso era íntegramente metabólico, con el techo saturado al 96 %, de modo que
2,7 mmol/L de lactato movían la FR ≤2,4 /min mientras movían la FC 25,6 /min. Dos pacientes con lactatos muy
distintos respiraban casi igual.

LA SOLUCIÓN, y es del propio núcleo. P2K-2 ya tiene la física: una **carga ácida metabólica** con dinámica propia
—producción desde el déficit efectivo de oxígeno, aclaramiento de primer orden—, el impulso respiratorio leído de
esa carga y sólo de ella, la FR desde la FR intrínseca y el impulso, la ventilación efectiva W, la PaCO₂ algebraica
en W y anclada a la PaCO₂ de llegada escrita del caso, y el pH desde HCO₃ y PaCO₂. En esa física **el lactato, la
deuda y el canal W no alcanzan ningún término de la FR**: el lactato deja de ser el motor de la ventilación.

Este módulo la ENCIENDE desde la capa de la Fase 3, sin editar `clinical_core/`: construye el perfil con
``dataclasses.replace`` y declara en las anclas los tres insumos que P2K-2 nombra.

EL ALCANCE, por decisión docente (D3). La mecánica respiratoria común (P2S-2) y el enlace
hipoventilación → oxigenación (``respiratory_quotient``, P2T-5) quedan **fuera**: D3 cierra la hemorragia digestiva
**sin alteración del intercambio gaseoso**. Y no eran prerrequisitos de la vía ácido-base, como se había declarado
antes: son prerrequisitos **uno del otro**. Encender la vía ácido-base exige exactamente tres ganancias.

POR QUÉ SE LLAMA ASÍ. Este módulo alcanza `clinical_core`, y el invariante de aislamiento
(`test_shadow_core_isolation`) sólo exime de eso a los módulos de la **capa de sombra declarada** y al código de
prueba. No pertenece a esa capa —nada registrado lo lee y añadirlo cambiaría la capa que cubre el digesto de los
artefactos—, así que es lo que de verdad es: una **declaración de estudio de desarrollo**, con el nombre de las
demás herramientas de este ciclo. El invariante es correcto y cazó la violación cuando el módulo se llamaba
`runtime_*`.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad, ni visible para el residente. El
candidato es el que el propio núcleo ya validó contra corridas completas (``acid_base.VALIDATION_CANDIDATE``), no
uno nuevo.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

STUDY_ID = "GI_ACID_BASE_DEVELOPMENT_CANDIDATE_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
DECISION_REFERENCE = "encargo del 2026-12-20, D2 (vía ácido-base) y D3 (sin intercambio gaseoso)"

#: Lo que D3 deja fuera, nombrado para que no se encienda por descuido.
OUT_OF_SCOPE = MappingProxyType({
    "respiratory_mechanics": "P2S-2, la mecánica respiratoria común: fuera por D3, y no es prerrequisito de la vía "
                             "ácido-base sino del enlace de intercambio gaseoso",
    "respiratory_quotient": "P2T-5, el enlace hipoventilación → oxigenación: fuera por D3, que cierra la hemorragia "
                            "digestiva SIN alteración del intercambio gaseoso",
    "distress_to_respiratory_drive_gain": "P2T-1, el lector de distrés respiratorio: no hay distrés respiratorio en "
                                          "una hemorragia digestiva",
})


class NotPartOfThisCandidate(Exception):
    """Algo que este candidato no enciende ni declara. Falla cerrado; nunca completa un valor."""


def _acid_base():
    from clinical_core import acid_base
    return acid_base


def candidate() -> dict:
    """El candidato, leído del propio núcleo y no escrito aquí.

    ``acid_base.VALIDATION_CANDIDATE`` es ``(ganancia del impulso, FR intrínseca 57m, FR intrínseca 72f, carga de
    equilibrio B, constante de aclaramiento tau)``, y es el que P2K-2 validó reconstruyendo R1-R4 contra corridas
    completas del núcleo con las filas de aguas arriba idénticas. La ganancia de producción es B / tau, que es la
    única combinación identificable.
    """
    ab = _acid_base()
    gain, i57, i72, burden, tau = ab.VALIDATION_CANDIDATE
    return {"acid_to_drive_gain": float(gain), "acid_clearance_tau_min": float(tau),
            "steady_burden_per_unit_of_deficit": float(burden), "deficit_to_acid_gain": float(burden) / float(tau),
            "intrinsic_respiratory_rate": {"gi_bleed_57m": float(i57), "gi_bleed_72f": float(i72)},
            "ventilation_efficiency": float(ab.EFFICIENCY),
            "provenance": ("clinical_core.acid_base.VALIDATION_CANDIDATE, inside the compatible set of "
                           "acid_base.arrival_compatibility() at the provisional +/- 3 /min arrival tolerance")}


def with_acid_base(profile):
    """El mismo perfil con la física ácido-base encendida, y nada más encendido.

    Las tres ganancias se declaran juntas porque el núcleo lo exige: parte de ellas dejaría la FR a medio definir.
    Un perfil que ya la tenga encendida se rechaza: este módulo no la redefine en silencio.
    """
    if getattr(profile, "acid_to_drive_gain", None) is not None:
        raise NotPartOfThisCandidate("this profile already declares the acid-base physiology: it is not redefined here")
    values = candidate()
    made = dataclasses.replace(profile, deficit_to_acid_gain=values["deficit_to_acid_gain"],
                               acid_clearance_tau_min=values["acid_clearance_tau_min"],
                               acid_to_drive_gain=values["acid_to_drive_gain"],
                               ventilation_efficiency=values["ventilation_efficiency"])
    for name in OUT_OF_SCOPE:
        got = getattr(made, name, None)
        if got not in (None, False):
            raise NotPartOfThisCandidate(f"{name} must stay off in this candidate: {OUT_OF_SCOPE[name]}")
    return made


def authored_gas(case_id: str) -> dict:
    """La gasometría de llegada que el caso ya tiene ESCRITA, del inventario de la familia. No se inventa ninguna."""
    ab = _acid_base()
    if case_id not in ab.CASES:
        raise NotPartOfThisCandidate(f"{case_id!r} is not one of the two haemorrhage cases this candidate covers")
    gas = ab.authored_gas(case_id)
    return {"arrival_bicarbonate": float(gas["hco3"]), "arrival_paco2": float(gas["paco2"]),
            "authored_ph": float(gas["ph"]), "source": gas["source"]}


def with_respiratory_inputs(anchors, case_id: str):
    """Las mismas anclas con los TRES insumos que P2K-2 nombra: la gasometría escrita y la FR intrínseca candidata.

    La gasometría viene del caso. La FR intrínseca es lo único candidato de los tres, y está dentro del conjunto
    compatible que el núcleo publica.
    """
    gas = authored_gas(case_id)
    intrinsic = candidate()["intrinsic_respiratory_rate"][case_id]
    # Ninguno de los tres se marca en ``declared``: no son PARÁMETROS DE CASO sino la capa de referencia
    # fisiológica, igual que la reserva cronotrópica de la Enmienda 4. El núcleo rechaza por nombre un parámetro
    # de caso que no conoce, y es correcto que lo haga.
    return dataclasses.replace(anchors, arrival_bicarbonate=gas["arrival_bicarbonate"],
                               arrival_paco2=gas["arrival_paco2"], intrinsic_respiratory_rate=intrinsic)


def statement() -> dict:
    return {"study": STUDY_ID, "clinically_approved": CLINICALLY_APPROVED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "decision_reference": DECISION_REFERENCE, "candidate": candidate(),
            "out_of_scope": dict(OUT_OF_SCOPE),
            "what_the_rr_no_longer_reads": ("lactate, the oxygen debt and the W channel reach no RR term in this "
                                            "physiology: the RR comes from the intrinsic rate and the acid burden"),
            "not_claimed": ("no clinical calibration, no approved parameter, no authority, nothing registered reads "
                            "this module and no resident-visible change")}
