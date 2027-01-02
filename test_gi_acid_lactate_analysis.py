"""El lactato y la vía ácido-base / ventilatoria de la hemorragia digestiva, medidos cantidad por cantidad.

**Dónde vive.** En la capa de prueba, con el prefijo `test_`, como los demás arneses de análisis de sólo lectura del
proyecto (FD-FAM2, FD-MECH2, `test_lactate_candidate_analysis.py`): así queda **fuera del censo de módulos raíz de la
aplicación**, que sigue en **370**, y la garantía de que la aplicación no alcanza ningún módulo `test_*` ni el núcleo
(`TD-505`) no se toca. No es un archivo de pruebas: no define ninguna, y `test_gi_acid_lactate.py` es quien lo
ejercita.

QUÉ PIDE EL MANDATO, Y QUÉ CONTESTA ESTO

* **Punto 12 (lactato).** «Consolida la Enmienda 8 y la secuencia entrega, demanda, extracción, metabolismo, deuda,
  producción y aclaramiento. Diferencia basal, exceso de llegada, producción y capacidad de aclaramiento. **No
  aceptes una caída sostenida artificial durante hipoperfusión progresiva sin explicar qué mecanismos la
  producen. No obligues al lactato a bajar inmediatamente después de tratar ni a responder dentro de un horizonte
  temporal por conveniencia educativa.**»
* **Punto 13 (respiración y gasometría).** «Separa demanda ventilatoria, compensación metabólica, ventilación
  alveolar, PaCO₂, bicarbonato, pH, oxigenación y contenido de oxígeno. **La taquipnea no debe depender
  exclusivamente del lactato. No confundir anemia con desaturación ni compensación con insuficiencia
  respiratoria.**»

Las siete cantidades del punto 12 **ya existen separadas** en el núcleo certificado: la Enmienda 8
(`clinical_core/oxygen_cascade.py`) las lee una a una y prueba cada separación contra el valor del propio núcleo,
bit a bit. Este arné **no las reimplementa**: las lee por `oxygen_cascade.read`, añade el metabolismo —que la
Enmienda 8 llama demanda y reserva de extracción— y mide lo que faltaba, que es el **comportamiento** de la cadena
entera sobre los dos pacientes de la familia, tratados y sin tratar, a 60, 120 y 240 minutos.

Las ocho del punto 13 también existen enteras (`clinical_core.derived.respiration`, diez cantidades), y el perfil
comprometido de esta familia **las rehúsa**: `acid_base_active` es `False` y el núcleo lanza `CoreInvariantError` en
vez de devolver un gas sin física detrás. La vía se mide aquí sobre la **copia de desarrollo** que
`runtime_shadow_families.with_acid_base` construye con el candidato que el propio núcleo validó
(`clinical_core.acid_base.VALIDATION_CANDIDATE`), sin tocar el adaptador registrado.

LO QUE ESTE ARNÉS **NO** HACE. No elige ninguna magnitud, no declara ningún parámetro, no toca `clinical_core/`, el
lector, `family_engine.py`, las concesiones, las instantáneas ni ningún registro sellado, no cambia el adaptador
registrado —de modo que `GI-D3` y `GI-D4` siguen abiertas— y no cablea ninguna pantalla. Es **sólo lectura**: la
única aritmética que hace fuera del núcleo es la **reproducción fuera del núcleo**, y existe para que la simulación
de una regla candidata pueda probarse **idéntica al núcleo** antes de decir nada sobre ella
(`reproduccion_fuera_del_nucleo`, error máximo exigido **0,0 exacto**).
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

import runtime_shadow_families as fam
from clinical_core import derived as dv
from clinical_core import integration as ig
from clinical_core import legacy_adapter as la
from clinical_core import oxygen_cascade as x8

#: Los dos casos de la familia. Son los únicos que la autoridad viva de desarrollo admite y los únicos que el
#: candidato ácido-base del núcleo cubre (`clinical_core.acid_base.CASES`).
CASOS = ("gi_bleed_57m", "gi_bleed_72f")
#: Los tres horizontes que el mandato anterior exige comprobar antes de adoptar nada medido a 240 minutos.
HORIZONTES = (60, 120, 240)
HORIZONTE_MAXIMO = max(HORIZONTES)

# =================================================================================================================
# 1 · las SIETE cantidades del punto 12, cada una con el sitio del núcleo de donde se lee
# =================================================================================================================
#: Nombre del mandato -> (campo de la lectura de la Enmienda 8, sitio canónico del núcleo, de quién es la cantidad).
#: «Común» quiere decir mecanismo compartido por las familias; «del paciente», declarado por el caso.
SIETE_ESLABONES: Mapping[str, tuple] = {
    "entrega": ("delivery_index", "clinical_core.derived.relative_delivery + effective_delivery "
                "(flujo x contenido arterial, indexado al arribo)", "MECANISMO_COMUN"),
    "demanda": ("demand_index", "clinical_core.state.AuxiliaryState.oxygen_demand "
                "(clinical_core.derived.oxygen_demand)", "MECANISMO_COMUN"),
    "extraccion": ("extraction_used", "clinical_core.derived.oxygen_balance.required_extraction, topada por "
                   "CoreProfile.oxygen_extraction_reserve", "MECANISMO_COMUN"),
    "metabolismo": ("effective_deficit", "clinical_core.derived.effective_oxygen_deficit: la demanda que queda "
                    "sin cubrir una vez agotada la extraccion", "MECANISMO_COMUN"),
    "deuda": ("accumulated_debt", "clinical_core.state.CoreState.D, integrada en integration._oxygen_debt "
              "(acumula con deficit, no se salda a traves de un minuto con deficit)", "MECANISMO_COMUN"),
    "produccion": ("lactate_production", "clinical_core.oxygen_cascade.lactate_terms.production = "
                   "debt_to_lactate_gain x D", "MECANISMO_COMUN"),
    "aclaramiento": ("lactate_clearance", "clinical_core.oxygen_cascade.lactate_terms.clearance = "
                     "exceso / lactate_clearance_tau_min", "MECANISMO_COMUN"),
}
#: Las cuatro que el punto 12 manda **diferenciar** dentro del lactato, con el sitio del núcleo de cada una.
CUATRO_DEL_LACTATO: Mapping[str, str] = {
    "basal": "clinical_core.derived.lactate_baseline(anchors) = lactato de llegada - exceso reversible declarado",
    "exceso_de_llegada": "Anchors.arrival_lactate_excess, copiado al estado de arribo en aux.lactate_excess_mmol_l",
    "produccion": "debt_to_lactate_gain x D, por minuto",
    "capacidad_de_aclaramiento": "exceso / lactate_clearance_tau_min, de primer orden y SIN compuerta de adecuacion "
                                 "mientras CoreProfile.lactate_clearance_adequacy_rule siga UNSET",
}

# =================================================================================================================
# 2 · las OCHO cantidades del punto 13, cada una con el sitio del núcleo de donde se lee
# =================================================================================================================
OCHO_RESPIRATORIAS: Mapping[str, str] = {
    "demanda_ventilatoria": "Respiration.intrinsic_rr y el cociente de demanda metabolica "
                            "(aux.oxygen_demand / Anchors.metabolic_demand_baseline), que es la produccion de CO2 "
                            "relativa: clinical_core.derived.alveolar_ventilation la divide",
    "compensacion_metabolica": "DriveComposition.acid_drive = acid_to_drive_gain x aux.metabolic_acid_burden, y la "
                               "frecuencia que esa pulsion expresa (rate_from_drive)",
    "ventilacion_alveolar": "Respiration.ventilation = eficiencia x (FR / FR intrinseca) / cociente de demanda",
    "paco2": "Respiration.paco2 = resting_paco2 / ventilacion",
    "bicarbonato": "Respiration.bicarbonate = HCO3 de llegada - (ardor actual - ardor de llegada)",
    "ph": "clinical_core.derived.carbonic_ph(HCO3, PaCO2) = 6,1 + log10(HCO3 / (0,03 x PaCO2))",
    "oxigenacion": "Derived.spo2 (clinical_core.derived._perfusion)",
    "contenido_de_oxigeno": "clinical_core.oxygen_cascade.arterial_content_rel = (Hb/Hb_a) x (SpO2/SpO2_a), "
                            "la cantidad que la Enmienda 8 separo del flujo",
}

# =================================================================================================================
# 3 · los escenarios: sin tratar y tratado, con las intervenciones que el propio núcleo publica
# =================================================================================================================
SIN_TRATAR = "sin_tratar"


def _sangre(ident: str, minuto: int, unidades: float):
    """Una unidad con los mismos valores que usa el adaptador heredado; ninguno elegido aquí."""
    from clinical_core.interventions.fluids import PackedRedCells
    return PackedRedCells(
        ident, minuto, unidades, None, 1 / 30.0,
        volume_ml_per_unit=la.LEGACY_LITERALS["blood_circulation_per_unit"][0] * la.LEGACY_ML_PER_CIRCULATION_UNIT,
        unit_hb_g_dl=la.PROVISIONAL_RED_CELL_UNIT_HB_G_DL)


def _cristaloide(ident: str, minuto: int, ml: float):
    import family_engine
    from clinical_core.interventions.fluids import Crystalloid
    gi = family_engine.GI_BLEED
    return Crystalloid(
        ident, minuto, ml, None, 100.0,
        effective_ml_per_ml=float(gi["crystalloid_per_ml"]) * la.LEGACY_ML_PER_CIRCULATION_UNIT,
        transient_share=float(gi["crystalloid_transient"]), leak_tau_min=float(gi["crystalloid_leak_tau_min"]))


def _hemostasia(ident: str, minuto: int):
    from clinical_core.logistics import EndoscopicHemostasis
    return EndoscopicHemostasis(ident, minuto)


#: Los escenarios del punto 12: sin tratar y tratado, precoz y tardío, con y sin contenido. Ninguna magnitud nueva:
#: los volúmenes y las unidades son los que la matriz ya publicada usa (`test_lactate_candidate.ESCENARIOS`).
ESCENARIOS: Mapping[str, tuple] = {
    SIN_TRATAR: (),
    "sangre_2u_min10": ((_sangre, ("s", 10, 2.0)),),
    "sangre_4u_min120": ((_sangre, ("s", 120, 4.0)),),
    "cristaloide_2l_min10": ((_cristaloide, ("c", 10, 2000.0)),),
    "hemostasia_min20": ((_hemostasia, ("h", 20)),),
    "sangre_y_hemostasia": ((_sangre, ("s", 10, 2.0)), (_hemostasia, ("h", 20))),
}


def adaptador(*, acido_base: bool):
    """El adaptador registrado de la familia, o su copia de desarrollo que declara la vía ácido-base.

    La copia no se registra nunca (`with_acid_base`), así que la autoridad viva de desarrollo de presión de GI, sus
    concesiones y sus instantáneas no la ven, y el adaptador registrado queda exactamente como está.
    """
    registrado = fam.REGISTERED_ADAPTERS["gi_bleed"]
    return fam.with_acid_base(registrado) if acido_base else registrado


def corrida(caso: str, escenario: str = SIN_TRATAR, *, acido_base: bool, minutos: int = HORIZONTE_MAXIMO):
    """La trayectoria del núcleo para un caso y un escenario. Sólo llama al núcleo: no calcula fisiología."""
    ad = adaptador(acido_base=acido_base)
    perfil = ad.profile(fam.COMMITTED)
    anclas = ad.anchors(caso, fam.COMMITTED)
    extra = tuple(hacer(*args) for hacer, args in ESCENARIOS[escenario])
    return ad, anclas, perfil, ig.run(anclas, tuple(ad.writers(caso, fam.COMMITTED)) + extra, int(minutos), perfil)


# =================================================================================================================
# 4 · la secuencia de siete eslabones, minuto a minuto, leída del núcleo
# =================================================================================================================
def secuencia(caso: str, escenario: str = SIN_TRATAR, *, acido_base: bool = False,
              minutos: int = HORIZONTE_MAXIMO) -> dict:
    """Los siete eslabones del punto 12 por minuto, cada uno leído de su sitio canónico del núcleo.

    Añade el lactato que el residente leería —redondeado al decimal que el laboratorio heredado muestra— para que la
    pregunta formativa («¿cambia el número?») no se conteste sobre cifras que nadie ve.
    """
    _, anclas, perfil, tr = corrida(caso, escenario, acido_base=acido_base, minutos=minutos)
    derivadas, filas = tr.derived(), []
    for minuto, estado in enumerate(tr.states):
        lectura = x8.read(estado, anclas, perfil, derived=derivadas[minuto])
        fila = {nombre: getattr(lectura, campo) for nombre, (campo, _sitio, _quien) in SIETE_ESLABONES.items()}
        fila |= {"minuto": minuto, "lactato": lectura.lactate, "exceso": lectura.lactate_excess,
                 "lactato_mostrado": round(lectura.lactate, 1), "frecuencia_respiratoria": derivadas[minuto].respiratory_rate,
                 "hb": estado.hb, "spo2": derivadas[minuto].spo2,
                 "contenido_arterial": lectura.arterial_content_rel, "flujo": lectura.flow_rel,
                 "ardor_acido": estado.aux.metabolic_acid_burden}
        filas.append(fila)
    return {"caso": caso, "escenario": escenario, "acido_base": bool(acido_base), "filas": tuple(filas),
            "anclas": anclas, "perfil": perfil, "trayectoria": tr}


def problemas_de_identidad(caso: str, escenario: str = SIN_TRATAR, *, acido_base: bool = False,
                           minutos: int = HORIZONTE_MAXIMO) -> list:
    """Las identidades de la Enmienda 8 sobre cada estado de la corrida. Vacía es el pase.

    No se reimplementan: es `oxygen_cascade.identity_problems`, que comprueba a la última cifra que las
    separaciones reconstruyen el valor del propio núcleo.
    """
    _, anclas, perfil, tr = corrida(caso, escenario, acido_base=acido_base, minutos=minutos)
    derivadas, problemas = tr.derived(), []
    for minuto, estado in enumerate(tr.states):
        problemas.extend(x8.identity_problems(estado, anclas, perfil, derived=derivadas[minuto]))
    return problemas


# =================================================================================================================
# 5 · las ocho cantidades respiratorias, minuto a minuto
# =================================================================================================================
def gasometria(caso: str, escenario: str = SIN_TRATAR, *, minutos: int = HORIZONTE_MAXIMO) -> dict:
    """Las ocho cantidades del punto 13 por minuto, con la vía ácido-base declarada sobre la copia de desarrollo.

    Cada una sale de `clinical_core.derived.respiration`, que devuelve diez; aquí se nombran con las palabras del
    mandato y se les añaden la oxigenación y el contenido, que viven en otras dos funciones del núcleo.
    """
    _, anclas, perfil, tr = corrida(caso, escenario, acido_base=True, minutos=minutos)
    derivadas, filas = tr.derived(), []
    for minuto, estado in enumerate(tr.states):
        r = dv.respiration(estado, anclas, perfil)
        composicion = dv.respiratory_drive_composition(estado, anclas, perfil)
        lectura = x8.read(estado, anclas, perfil, derived=derivadas[minuto])
        filas.append({
            "minuto": minuto,
            "demanda_ventilatoria": estado.aux.oxygen_demand / anclas.metabolic_demand_baseline,
            "frecuencia_intrinseca": r.intrinsic_rr,
            "compensacion_metabolica": composicion.acid_drive,
            "frecuencia_respiratoria": r.respiratory_rate,
            "ventilacion_alveolar": r.ventilation,
            "paco2": r.paco2,
            "bicarbonato": r.bicarbonate,
            "ph": r.ph,
            "oxigenacion": derivadas[minuto].spo2,
            "contenido_de_oxigeno": lectura.arterial_content_rel,
            "ardor_acido": r.acid_burden,
            "paco2_en_reposo": r.resting_paco2,
            "eficiencia": r.efficiency,
            "lactato": derivadas[minuto].lactate,
        })
    return {"caso": caso, "escenario": escenario, "filas": tuple(filas), "anclas": anclas, "perfil": perfil}


def cobertura_del_gas() -> dict:
    """Si el gas se **lee** al arribo con el perfil registrado y con la copia, por caso. Mide el rechazo, no lo supone."""
    salida = {}
    for acido_base in (False, True):
        ad = adaptador(acido_base=acido_base)
        perfil = ad.profile(fam.COMMITTED)
        for caso in CASOS:
            anclas = ad.anchors(caso, fam.COMMITTED)
            try:
                dv.respiration(dv.arrival_state(anclas, perfil), anclas, perfil)
                veredicto = "LEIDO"
            except Exception as error:                                     # noqa: BLE001 - el tipo es el dato
                veredicto = type(error).__name__
            salida[caso, "con_acido_base" if acido_base else "registrado"] = veredicto
    return salida


# =================================================================================================================
# 6 · el arribo SOBREDETERMINADO: la PaCO2 en reposo que el ancla implica
# =================================================================================================================
#: Qué cantidad cedería en cada reconciliación. Ninguna se elige aquí: las tres se miden y se publican juntas.
RECONCILIACIONES = ("la PaCO2 en reposo deja de ser la del paciente de referencia",
                    "la frecuencia respiratoria intrinseca del caso deja de ser 16 /min",
                    "la ganancia de ardor a pulsion deja de ser la comun de las trece familias")


def arribo_sobredeterminado(caso: str) -> dict:
    """Las cuatro cifras del arribo que no pueden ser ciertas a la vez, y las tres reconciliaciones, cuantificadas.

    El caso declara su frecuencia respiratoria, su gas y —por el candidato— su frecuencia intrínseca; el perfil común
    declara una PaCO2 de referencia de 40 mmHg. De las cuatro, **tres** determinan la cuarta, así que el arribo está
    sobredeterminado y el modelo tiene que ceder en una. Esta función dice en cuánto, por cada una, sin elegir.
    """
    ad = adaptador(acido_base=True)
    perfil, anclas = ad.profile(fam.COMMITTED), ad.anchors(caso, fam.COMMITTED)
    estado = dv.arrival_state(anclas, perfil)
    r = dv.respiration(estado, anclas, perfil)
    intrinseca, ardor = dv.intrinsic_respiratory_rate(anclas), dv.arrival_acid_burden(anclas, perfil)
    referencia, saturacion = perfil.paco2_reference_mmhg, perfil.rr_drive_saturation
    # (1) ceder la PaCO2 en reposo: es lo que el modelo hace hoy.
    reposo = r.resting_paco2
    # (2) ceder la frecuencia intrinseca: la que haria reposo == referencia, con el mismo gas y la misma ganancia.
    incremento = saturacion * (1.0 - math.exp(-r.drive / saturacion))
    objetivo = float(anclas.arrival_paco2) / referencia           # ventilacion que deja la PaCO2 de llegada
    intrinseca_necesaria = None if objetivo >= 1.0 else incremento / (1.0 / objetivo - 1.0)
    # (3) ceder la ganancia de ardor a pulsion: la que haria reposo == referencia con la intrinseca declarada.
    frecuencia_necesaria = intrinseca / objetivo
    exceso = frecuencia_necesaria - intrinseca
    ganancia_necesaria = (None if not 0.0 < exceso < saturacion else
                          -saturacion * math.log(1.0 - exceso / saturacion) / ardor)
    return {
        "caso": caso,
        "declaradas": {"frecuencia_respiratoria_del_caso": anclas.respiratory_rate,
                       "paco2_del_caso": anclas.arrival_paco2, "bicarbonato_del_caso": anclas.arrival_bicarbonate,
                       "frecuencia_intrinseca_del_candidato": intrinseca,
                       "paco2_de_referencia_del_perfil": referencia,
                       "ganancia_de_ardor_a_pulsion": perfil.acid_to_drive_gain},
        "paco2_en_reposo_implicada": reposo,
        "exceso_sobre_la_referencia": reposo - referencia,
        "frecuencia_del_modelo_al_arribo": r.respiratory_rate,
        "desajuste_con_la_del_caso": r.respiratory_rate - anclas.respiratory_rate,
        "reconciliaciones": {
            RECONCILIACIONES[0]: {"queda_en": reposo, "coste_mmhg": reposo - referencia},
            RECONCILIACIONES[1]: {"queda_en": intrinseca_necesaria,
                                  "coste_por_minuto": None if intrinseca_necesaria is None
                                  else intrinseca_necesaria - intrinseca},
            RECONCILIACIONES[2]: {"queda_en": ganancia_necesaria,
                                  "frecuencia_del_modelo_que_implica": frecuencia_necesaria,
                                  "desajuste_que_deja": frecuencia_necesaria - anclas.respiratory_rate},
        },
        "ninguna_elegida": "las tres se publican juntas; elegir una es una decision docente y no se toma aqui",
    }


# =================================================================================================================
# 7 · la REPRODUCCIÓN FUERA DEL NÚCLEO, y la compuerta de adecuación de la Enmienda 8 sobre ella
# =================================================================================================================
@dataclass(frozen=True)
class Reproduccion:
    """Las dos cinéticas rehechas fuera del núcleo, con su error contra el núcleo y su versión con compuerta.

    La reproducción existe **sólo** para poder simular una regla candidata sin tocar `clinical_core/`, y es legítima
    únicamente mientras su error contra el núcleo sea **0,0 exacto**. No es una segunda implementación de la
    fisiología: es la misma recurrencia, leída de `derived.lactate_after_minute` y de `acid_burden_after_minute`,
    alimentada con la serie de déficit que el propio núcleo produjo.

    Por qué la simulación es exacta y no una aproximación: ni el lactato ni el ardor ácido retroalimentan nada aguas
    arriba —`respiration` no lee lactato ni D, la ventilación no realimenta ningún quimiorreflejo y la entrega no
    lee ninguno de los dos—, así que una compuerta sobre el término de aclaramiento **no cambia la serie de déficit
    ni la de D**. Eso se comprueba, no se afirma: `error_maximo` vuelve a derivar las dos series sin compuerta y las
    compara con las del núcleo.
    """

    lactato: tuple
    lactato_con_compuerta: tuple
    ardor: tuple
    ardor_con_compuerta: tuple
    error_maximo_lactato: float
    error_maximo_ardor: float
    deficit: tuple
    bicarbonato: tuple
    bicarbonato_con_compuerta: tuple


def reproduccion_fuera_del_nucleo(caso: str, escenario: str = SIN_TRATAR, *,
                                  minutos: int = HORIZONTE_MAXIMO) -> Reproduccion:
    """Las dos cinéticas rehechas minuto a minuto y, en paralelo, con la compuerta `ADEQUACY_GATES_CLEARANCE`.

    La compuerta es la de la Enmienda 8 y se lee de ella (`oxygen_cascade.clearance_factor`): es **binaria**, lee el
    predicado de adecuación del propio núcleo (`déficit efectivo == 0`) y **no introduce ninguna magnitud**. Aquí se
    aplica a los dos términos de aclaramiento de primer orden que la familia tiene —el del lactato, que es el que la
    Enmienda 8 nombra, y el del **ardor ácido**, que no nombra— para poder medir qué cambiaría cada uno.
    """
    _, anclas, perfil, tr = corrida(caso, escenario, acido_base=True, minutos=minutos)
    derivadas = tr.derived()
    deficit = tuple(x8.read(tr.states[m], anclas, perfil, derived=derivadas[m]).effective_deficit
                    for m in range(len(tr.states)))
    base, piso = dv.lactate_baseline(anclas), min(perfil.lactate_floor, anclas.lactate)
    hco3_llegada, ardor_llegada = dv.arrival_bicarbonate(anclas, perfil), dv.arrival_acid_burden(anclas, perfil)
    exceso = exceso_c = dv.lactate_excess(tr.states[0])
    ardor = ardor_c = ardor_llegada
    lac, lac_c, ard, ard_c, err_l, err_a = [], [], [], [], 0.0, 0.0
    for minuto in range(len(tr.states)):
        lac.append(max(piso, base + exceso))
        lac_c.append(max(piso, base + exceso_c))
        ard.append(ardor)
        ard_c.append(ardor_c)
        err_l = max(err_l, abs(lac[-1] - derivadas[minuto].lactate))
        err_a = max(err_a, abs(ardor - tr.states[minuto].aux.metabolic_acid_burden))
        if minuto == len(tr.states) - 1:
            break
        d, deuda = deficit[minuto], tr.states[minuto].D
        factor = x8.clearance_factor(d, x8.ADEQUACY_GATES_CLEARANCE)
        exceso = exceso + perfil.debt_to_lactate_gain * deuda - exceso / perfil.lactate_clearance_tau_min
        exceso_c = (exceso_c + perfil.debt_to_lactate_gain * deuda
                    - (exceso_c / perfil.lactate_clearance_tau_min) * factor)
        ardor = ardor + perfil.deficit_to_acid_gain * d - ardor / perfil.acid_clearance_tau_min
        ardor_c = ardor_c + perfil.deficit_to_acid_gain * d - (ardor_c / perfil.acid_clearance_tau_min) * factor
    return Reproduccion(
        tuple(lac), tuple(lac_c), tuple(ard), tuple(ard_c), err_l, err_a, deficit,
        tuple(hco3_llegada - (valor - ardor_llegada) for valor in ard),
        tuple(hco3_llegada - (valor - ardor_llegada) for valor in ard_c))


def deficit_de_equilibrio(caso: str) -> dict:
    """El déficit al que la producción de ardor ácido iguala a su aclaramiento, y el minuto en que el curso lo cruza.

    Es el mecanismo que explica una caída sostenida sin inventar nada: mientras el déficit efectivo esté **por
    debajo** de `ardor_de_llegada / tau_acido / ganancia`, el término de aclaramiento supera al de producción y el
    ardor **baja**, aunque el paciente empeore por todas las demás cantidades de la cascada.
    """
    ad = adaptador(acido_base=True)
    perfil, anclas = ad.profile(fam.COMMITTED), ad.anchors(caso, fam.COMMITTED)
    ardor = dv.arrival_acid_burden(anclas, perfil)
    umbral = ardor / perfil.acid_clearance_tau_min / perfil.deficit_to_acid_gain
    rep = reproduccion_fuera_del_nucleo(caso)
    cruce = next((m for m, d in enumerate(rep.deficit) if d > umbral), None)
    minimo = min(range(len(rep.ardor)), key=lambda m: rep.ardor[m])
    minimo_c = min(range(len(rep.ardor_con_compuerta)), key=lambda m: rep.ardor_con_compuerta[m])
    return {"caso": caso, "ardor_de_llegada": ardor, "deficit_de_equilibrio": umbral,
            "minuto_en_que_el_curso_lo_cruza": cruce,
            "minuto_del_minimo_del_ardor": minimo, "minimo_del_ardor": rep.ardor[minimo],
            "minuto_del_minimo_con_compuerta": minimo_c,
            "minutos_de_caida_sostenida": minimo,
            "bicarbonato_a_240_con_compuerta": rep.bicarbonato_con_compuerta[-1]}


def compuerta_de_adecuacion(caso: str, escenario: str = SIN_TRATAR) -> dict:
    """Qué cambiaría la regla de la Enmienda 8 si la declarara un perfil, y qué costaría, con sus cifras.

    Se mide sobre los DOS términos de aclaramiento de primer orden que esta familia tiene, no sólo sobre el que la
    Enmienda 8 nombra. La regla no se adopta aquí, y declararla exigiría **una enmienda del núcleo**: el campo
    `CoreProfile.lactate_clearance_adequacy_rule` existe desde la Enmienda 8 pero **ningún lector del núcleo lo
    lee** —`derived.lactate_after_minute` no lo consulta y `integration` no importa `oxygen_cascade`—, de modo que
    declararlo en un perfil hoy no cambiaría ni una cifra.
    """
    rep = reproduccion_fuera_del_nucleo(caso, escenario)
    sostenida_sin, _ = _bajada_mas_larga(rep.ardor)
    sostenida_con, _ = _bajada_mas_larga(rep.ardor_con_compuerta)
    return {
        "caso": caso, "escenario": escenario, "regla": x8.ADEQUACY_GATES_CLEARANCE,
        "error_de_la_reproduccion": (rep.error_maximo_lactato, rep.error_maximo_ardor),
        "lactato": {m: {"sin_compuerta": rep.lactato[m], "con_compuerta": rep.lactato_con_compuerta[m],
                        "diferencia": rep.lactato_con_compuerta[m] - rep.lactato[m]} for m in HORIZONTES},
        "ardor_acido": {m: {"sin_compuerta": rep.ardor[m], "con_compuerta": rep.ardor_con_compuerta[m],
                            "diferencia": rep.ardor_con_compuerta[m] - rep.ardor[m]} for m in HORIZONTES},
        "bicarbonato": {m: {"sin_compuerta": rep.bicarbonato[m], "con_compuerta": rep.bicarbonato_con_compuerta[m]}
                        for m in HORIZONTES},
        "bajada_mas_larga_del_ardor": {"sin_compuerta": sostenida_sin, "con_compuerta": sostenida_con},
        "lo_que_arregla": "la caida sostenida del ardor acido durante hipoperfusion progresiva: el minimo del ardor "
                          "pasa del minuto de su propio equilibrio al minuto 1",
        "lo_que_no_arregla": "el brazo tratado: el deficit se abole y la compuerta queda inerte (factor 1), de modo "
                             "que la PaCO2 del paciente que mejora sigue subiendo hacia la de reposo",
        "lo_que_cuesta": "sin tratar y a 240 minutos el bicarbonato llega a un valor que ninguna revision humana ha "
                         "visto; la regla es binaria y un aclaramiento PARCIAL --probablemente la fisiologia mas "
                         "cierta-- exige una magnitud que nadie ha identificado",
        "exige": "una enmienda del nucleo: el campo del perfil existe y ningun lector del nucleo lo lee",
    }


# =================================================================================================================
# 8 · las tres prohibiciones clínicas del mandato, medidas como pase o fallo
# =================================================================================================================
CAIDA_SOSTENIDA = "NO_SUSTAINED_FALL_DURING_PROGRESSIVE_HYPOPERFUSION"
TAQUIPNEA_SOLO_LACTATO = "TACHYPNOEA_DOES_NOT_DEPEND_ON_THE_LACTATE_ALONE"
ANEMIA_NO_ES_DESATURACION = "ANAEMIA_IS_NOT_READ_AS_DESATURATION"
COMPENSACION_NO_ES_FRACASO = "COMPENSATION_IS_NOT_READ_AS_RESPIRATORY_FAILURE"
PROHIBICIONES = (CAIDA_SOSTENIDA, TAQUIPNEA_SOLO_LACTATO, ANEMIA_NO_ES_DESATURACION, COMPENSACION_NO_ES_FRACASO)

#: Cuántos minutos seguidos de bajada cuentan como «sostenida». No es una magnitud fisiológica: es la resolución de
#: la pregunta, y se declara para que el veredicto no dependa de mirar un gráfico.
MINUTOS_PARA_SOSTENIDA = 20
#: La PaCO2 por encima de la cual la lectura clínica del panel es hipercapnia. Leída del umbral que el propio
#: repositorio ya usa para hablar de insuficiencia ventilatoria en el asma, no elegida aquí.
PACO2_HIPERCAPNICA = 45.0


def _bajada_mas_larga(serie: Sequence[float]) -> tuple:
    """(longitud, primer minuto) del tramo más largo de bajada estricta. Sin tolerancias."""
    mejor, mejor_inicio, actual, inicio = 0, None, 0, 0
    for minuto in range(1, len(serie)):
        if serie[minuto] < serie[minuto - 1]:
            actual = actual + 1 if actual else 1
            inicio = minuto - actual if actual > 1 else minuto - 1
        else:
            actual, inicio = 0, minuto
        if actual > mejor:
            mejor, mejor_inicio = actual, inicio
    return mejor, mejor_inicio


def prohibiciones(caso: str, *, acido_base: bool) -> dict:
    """Las cuatro prohibiciones del mandato sobre la configuración dada, cada una con la cifra que la decide.

    «Pasa» quiere decir que la conducta prohibida **no se mide** en este caso con esta configuración; no quiere decir
    que la fisiología esté validada clínicamente, que no lo está en ninguna de las dos.
    """
    seq = secuencia(caso, SIN_TRATAR, acido_base=acido_base)
    lactato = [fila["lactato"] for fila in seq["filas"]]
    tratado = secuencia(caso, "sangre_2u_min10", acido_base=acido_base)
    largo_lactato, desde = _bajada_mas_larga(lactato)
    salida = {"caso": caso, "acido_base": bool(acido_base), "veredictos": {}}
    salida["veredictos"][CAIDA_SOSTENIDA] = {
        "pasa": largo_lactato < MINUTOS_PARA_SOSTENIDA,
        "lactato_bajada_mas_larga_min": largo_lactato, "desde_el_minuto": desde,
        "deficit_efectivo_sube": seq["filas"][-1]["metabolismo"] > seq["filas"][0]["metabolismo"],
        "lactato_en_los_tres_horizontes": {m: lactato[m] for m in HORIZONTES},
    }
    if acido_base:
        ardor = [fila["ardor_acido"] for fila in seq["filas"]]
        largo_ardor, desde_ardor = _bajada_mas_larga(ardor)
        salida["veredictos"][CAIDA_SOSTENIDA] |= {
            "pasa": largo_lactato < MINUTOS_PARA_SOSTENIDA and largo_ardor < MINUTOS_PARA_SOSTENIDA,
            "ardor_bajada_mas_larga_min": largo_ardor, "ardor_desde_el_minuto": desde_ardor}
    salida["veredictos"][TAQUIPNEA_SOLO_LACTATO] = taquipnea_y_lactato(caso, acido_base=acido_base)
    hb = [fila["hb"] for fila in seq["filas"]]
    spo2 = [fila["spo2"] for fila in seq["filas"]]
    contenido = [fila["contenido_arterial"] for fila in seq["filas"]]
    salida["veredictos"][ANEMIA_NO_ES_DESATURACION] = {
        "pasa": len(set(spo2)) == 1 and hb[-1] < hb[0] and contenido[-1] < contenido[0],
        "hb": (hb[0], hb[-1]), "spo2_distintas": sorted(set(spo2)), "contenido": (contenido[0], contenido[-1]),
        "lectura": "la anemia baja el CONTENIDO arterial y no la saturacion: son dos factores separados de la "
                   "entrega desde la Enmienda 8",
    }
    if acido_base:
        gas = gasometria(caso, "sangre_2u_min10")
        paco2 = [fila["paco2"] for fila in gas["filas"]]
        frecuencia = [fila["frecuencia_respiratoria"] for fila in gas["filas"]]
        salida["veredictos"][COMPENSACION_NO_ES_FRACASO] = {
            "pasa": max(paco2) < PACO2_HIPERCAPNICA,
            "paco2_tratado": {m: paco2[m] for m in (0,) + HORIZONTES},
            "frecuencia_tratada": {m: frecuencia[m] for m in (0,) + HORIZONTES},
            "paco2_en_reposo_implicada": gas["filas"][0]["paco2_en_reposo"],
            "deficit_abolido_en_el_minuto": next(
                (m for m, fila in enumerate(secuencia(caso, "sangre_2u_min10", acido_base=True)["filas"])
                 if m > 10 and fila["metabolismo"] == 0.0), None),
            "lectura": "un paciente transfundido cuyo deficit de oxigeno se abolio desarrolla una PaCO2 que sube y "
                       "una frecuencia que baja, porque al ceder el ardor acido la ventilacion vuelve hacia la de "
                       "reposo, y la de reposo que el ancla implica es hipercapnica",
        }
    else:
        salida["veredictos"][COMPENSACION_NO_ES_FRACASO] = {
            "pasa": None, "lectura": "sin la via acido-base no hay PaCO2 que leer: el nucleo la rehusa y el motor "
                                     "heredado devuelve el dato de llegada de la investigacion, que no evoluciona"}
    salida["fallan"] = tuple(sorted(nombre for nombre, item in salida["veredictos"].items()
                                    if item.get("pasa") is False))
    return salida


# =================================================================================================================
# 9 · los controles negativos: cada uno aísla UN acoplamiento, y ninguno toca el núcleo
# =================================================================================================================
#: Cada control, con lo que mide y lo que debería pasar si el acoplamiento que nombra existe de verdad.
CONTROLES: Mapping[str, str] = {
    "produccion_apagada": "con `debt_to_lactate_gain = 0` la produccion de lactato es exactamente 0 y la separacion "
                          "entre tratado y sin tratar se vuelve exactamente 0: atribuye el lactato a la deuda",
    "produccion_de_ardor_apagada": "con `deficit_to_acid_gain = 0` el ardor acido solo se aclara: atribuye la "
                                   "produccion de ardor al deficit efectivo del minuto",
    "lactato_pinchado": "un exceso de lactato imposible inyectado en el estado: con la via acido-base la frecuencia "
                        "respiratoria NO se mueve, y sin ella si: es la medida directa de la prohibicion del punto 13",
    "hemoglobina_pinchada": "una hemoglobina imposible inyectada en el estado: baja el contenido arterial y deja la "
                            "saturacion quieta: anemia no es desaturacion",
}
#: Los pinchazos. Valores **imposibles a propósito**, para que no puedan coincidir por azar con los del núcleo.
PINCHAZO_LACTATO_MMOL_L = 90.0
PINCHAZO_HEMOGLOBINA_G_DL = 0.9


def _con_perfil(caso: str, *, acido_base: bool, **campos):
    ad = adaptador(acido_base=acido_base)
    perfil = dataclasses.replace(ad.profile(fam.COMMITTED), **campos)
    anclas = ad.anchors(caso, fam.COMMITTED)
    return ad, anclas, perfil


def control_produccion_apagada(caso: str) -> dict:
    """Con la ganancia de deuda a lactato en 0, la separación tratado / sin tratar tiene que ser exactamente 0."""
    salida = {}
    for apagada in (False, True):
        ad, anclas, perfil = _con_perfil(caso, acido_base=False,
                                        **({"debt_to_lactate_gain": 0.0} if apagada else {}))
        cursos = {}
        for escenario in (SIN_TRATAR, "sangre_2u_min10"):
            extra = tuple(hacer(*args) for hacer, args in ESCENARIOS[escenario])
            tr = ig.run(anclas, tuple(ad.writers(caso, fam.COMMITTED)) + extra, HORIZONTE_MAXIMO, perfil)
            cursos[escenario] = [d.lactate for d in tr.derived()]
        salida["apagada" if apagada else "viva"] = {
            "separacion": {m: cursos[SIN_TRATAR][m] - cursos["sangre_2u_min10"][m] for m in HORIZONTES},
            "maxima": max(abs(a - b) for a, b in zip(cursos[SIN_TRATAR], cursos["sangre_2u_min10"])),
        }
    return salida


def control_produccion_de_ardor_apagada(caso: str) -> dict:
    """Con la ganancia de déficit a ardor en 0, el ardor sólo se aclara y baja en cada minuto sin excepción."""
    salida = {}
    for apagada in (False, True):
        ad, anclas, perfil = _con_perfil(caso, acido_base=True,
                                        **({"deficit_to_acid_gain": 0.0} if apagada else {}))
        tr = ig.run(anclas, tuple(ad.writers(caso, fam.COMMITTED)), HORIZONTE_MAXIMO, perfil)
        ardor = [estado.aux.metabolic_acid_burden for estado in tr.states]
        salida["apagada" if apagada else "viva"] = {
            "ardor": {m: ardor[m] for m in (0,) + HORIZONTES},
            "minutos_que_suben": sum(1 for m in range(1, len(ardor)) if ardor[m] > ardor[m - 1]),
        }
    return salida


def taquipnea_y_lactato(caso: str, *, acido_base: bool) -> dict:
    """Pincha un exceso de lactato imposible en el estado y mide si la frecuencia respiratoria lo sigue.

    Es la medida directa de «la taquipnea no debe depender exclusivamente del lactato»: con la vía ácido-base
    declarada la pulsión lee el ardor ácido y **ningún** término lee el lactato, así que la frecuencia no se mueve
    ni en la novena cifra; sin la vía, la frecuencia del núcleo es una función del lactato y **sólo** del lactato,
    más el canal `W`, que en esta familia vale 0 en los 241 minutos.
    """
    ad = adaptador(acido_base=acido_base)
    perfil, anclas = ad.profile(fam.COMMITTED), ad.anchors(caso, fam.COMMITTED)
    tr = ig.run(anclas, tuple(ad.writers(caso, fam.COMMITTED)), HORIZONTE_MAXIMO, perfil)
    filas = []
    for minuto in (0, 60, 120, 240):
        estado = tr.states[minuto]
        pinchado = dataclasses.replace(
            estado, aux=dataclasses.replace(estado.aux, lactate_excess_mmol_l=PINCHAZO_LACTATO_MMOL_L))
        antes, despues = dv.derive(estado, anclas, perfil), dv.derive(pinchado, anclas, perfil)
        filas.append({"minuto": minuto, "lactato": antes.lactate, "lactato_pinchado": despues.lactate,
                      "frecuencia": antes.respiratory_rate, "frecuencia_pinchada": despues.respiratory_rate,
                      "delta": despues.respiratory_rate - antes.respiratory_rate})
    movidos = tuple(fila["minuto"] for fila in filas if fila["delta"] != 0.0)
    canal_w = sorted({estado.W for estado in tr.states})
    return {"pasa": not movidos, "caso": caso, "acido_base": bool(acido_base), "filas": tuple(filas),
            "minutos_en_que_la_frecuencia_sigue_al_lactato": movidos, "canal_W_en_el_curso": canal_w,
            "lectura": ("la pulsion respiratoria lee el ardor acido y ningun termino lee el lactato"
                        if acido_base else
                        "la frecuencia del nucleo es funcion del lactato y solo del lactato mas el canal W")}


def control_hemoglobina_pinchada(caso: str) -> dict:
    """Pincha una hemoglobina imposible y mide qué se mueve: el contenido arterial sí, la saturación no."""
    ad = adaptador(acido_base=False)
    perfil, anclas = ad.profile(fam.COMMITTED), ad.anchors(caso, fam.COMMITTED)
    tr = ig.run(anclas, tuple(ad.writers(caso, fam.COMMITTED)), HORIZONTE_MAXIMO, perfil)
    filas = []
    for minuto in (0, 60, 240):
        estado = tr.states[minuto]
        pinchado = dataclasses.replace(estado, hb=PINCHAZO_HEMOGLOBINA_G_DL)
        antes = x8.read(estado, anclas, perfil)
        despues = x8.read(pinchado, anclas, perfil)
        filas.append({"minuto": minuto, "contenido": antes.arterial_content_rel,
                      "contenido_pinchado": despues.arterial_content_rel,
                      "spo2": dv.derive(estado, anclas, perfil).spo2,
                      "spo2_pinchada": dv.derive(pinchado, anclas, perfil).spo2,
                      "flujo": antes.flow_rel, "flujo_pinchado": despues.flow_rel})
    return {"pasa": all(fila["spo2"] == fila["spo2_pinchada"] and fila["contenido_pinchado"] < fila["contenido"]
                        for fila in filas), "caso": caso, "filas": tuple(filas)}


def controles_negativos(caso: str) -> dict:
    """Los cuatro controles, juntos. Cada uno aísla un acoplamiento y ninguno toca `clinical_core/`."""
    return {"produccion_apagada": control_produccion_apagada(caso),
            "produccion_de_ardor_apagada": control_produccion_de_ardor_apagada(caso),
            "lactato_pinchado": {"con_acido_base": taquipnea_y_lactato(caso, acido_base=True),
                                 "sin_acido_base": taquipnea_y_lactato(caso, acido_base=False)},
            "hemoglobina_pinchada": control_hemoglobina_pinchada(caso)}


# =================================================================================================================
# 9.5 · la señal terapéutica de la frecuencia respiratoria: la del núcleo contra la del motor heredado
# =================================================================================================================
#: El minuto al que el recorrido del centinela ya publicado compara tratado contra el reloj solo, y sus dos cifras
#: para la frecuencia respiratoria. **No se vuelven a medir**: se CITAN con su sitio, porque correr el centinela
#: cuesta diecinueve minutos y su resultado está publicado y fechado.
MINUTO_DEL_CENTINELA = 45
FRECUENCIA_HEREDADA_EN_EL_CENTINELA = {"tratado": 21.0, "reloj_solo": 28.0}
SITIO_DEL_CENTINELA = ("docs/PHASE16_ENGINE_ATTRIBUTION.md §5.3, fila `respiratory_rate`: 35 de 46 minutos difieren, "
                       "el primero es el 12, y al minuto 45 el brazo tratado marca 21 /min contra 28 /min del reloj "
                       "solo. §4.1 fila 6 anade que el motor heredado la GOBIERNA en los 46 minutos")


def senal_terapeutica_de_la_frecuencia(caso: str) -> dict:
    """Cuánto separa la frecuencia respiratoria a un paciente tratado de uno que sigue sangrando, en cada motor.

    Es la pregunta que decide si transferir este dominio hoy mejoraría o empeoraría lo que el residente ve, y la
    contesta con la cifra de los dos motores al **mismo** minuto. El del motor heredado se cita del recorrido del
    centinela ya publicado; los del núcleo se miden aquí en sus dos configuraciones.
    """
    salida = {"caso": caso, "minuto": MINUTO_DEL_CENTINELA, "sitio_del_heredado": SITIO_DEL_CENTINELA,
              "heredado": dict(FRECUENCIA_HEREDADA_EN_EL_CENTINELA)}
    salida["heredado"]["separacion"] = (FRECUENCIA_HEREDADA_EN_EL_CENTINELA["reloj_solo"]
                                        - FRECUENCIA_HEREDADA_EN_EL_CENTINELA["tratado"])
    for acido_base in (False, True):
        sin = secuencia(caso, SIN_TRATAR, acido_base=acido_base)["filas"]
        tratado = secuencia(caso, "sangre_2u_min10", acido_base=acido_base)["filas"]
        clave = "nucleo_con_acido_base" if acido_base else "nucleo_sin_acido_base"
        salida[clave] = {
            "llegada": sin[0]["frecuencia_respiratoria"],
            "reloj_solo": sin[MINUTO_DEL_CENTINELA]["frecuencia_respiratoria"],
            "tratado": tratado[MINUTO_DEL_CENTINELA]["frecuencia_respiratoria"],
            "separacion": (sin[MINUTO_DEL_CENTINELA]["frecuencia_respiratoria"]
                           - tratado[MINUTO_DEL_CENTINELA]["frecuencia_respiratoria"]),
            "sube_sin_tratar": sin[MINUTO_DEL_CENTINELA]["frecuencia_respiratoria"] > sin[0]["frecuencia_respiratoria"],
        }
    salida["lectura"] = (
        "transferir este dominio hoy cambiaria una senal de 7 /min por una de 0,06 /min sin la via acido-base, o por "
        "una que BAJA mientras el paciente sangra con ella: las dos son peores para el residente que la heredada, y "
        "esa es la razon medida por la que esta etapa no lo transfiere")
    return salida


# =================================================================================================================
# 10 · lo que esta medición NO demuestra
# =================================================================================================================
def lo_que_no_demuestra() -> tuple:
    return (
        "no demuestra que la hemorragia digestiva produzca acido por el mismo acoplamiento deficit -> acido que un "
        "infarto o una crisis asmatica: eso es `GI-D3` y sigue abierto a decision docente",
        "no demuestra que la cinetica del lactato del nucleo sea la correcta: eso es `GI-D4`, y su premisa publicada "
        "--que la produccion responde al deficit de entrega-- ya estaba medida como falsa (lee la deuda, un stock)",
        "no elige la severidad de llegada de ninguno de los dos casos: la razon de entrega, la deuda de llegada y el "
        "exceso reversible siguen siendo regiones con sus testigos, ninguno elegido",
        "no valida clinicamente ni educativamente nada, no aprueba ninguna magnitud provisional y no amplia ninguna "
        "autoridad",
        "no mide la mecanica respiratoria ni el trabajo respiratorio: el canal comun existe y vale 0 en esta familia, "
        "y el perfil no declara ninguno de sus dos lectores",
        "no mide el gas del motor heredado como si evolucionara: `family_engine::_diagnostic` copia el dato de "
        "llegada de la investigacion, que no cambia en el encuentro (medido en `docs/PHASE16_ENGINE_ATTRIBUTION.md`)",
    )
