"""Las cinco fuentes de la consciencia y la regla del colapso: capa de análisis de desarrollo, **sólo lectura**.

Responde el punto 3 del mandato del 2026-12-28 midiendo, no declarando. No escribe ningún canal, no elige ninguna
regla y no toca `clinical_core/`: el módulo lee lo que el núcleo ya calcula. Lleva prefijo `test_` para quedar fuera
del censo de módulos raíz, como los demás arneses de análisis (precedente FD-FAM2, FD-MECH2).

LAS CINCO FUENTES QUE PIDE EL MANDATO, Y DÓNDE ENTRAN HOY
---------------------------------------------------------
| fuente                        | canal de hoy | ¿escritor propio? | ¿reversible en el encuentro? |
|-------------------------------|--------------|-------------------|------------------------------|
| flujo                         | `F`          | no: comparte       | sí                           |
| contenido de oxígeno          | `F`          | no: comparte       | sí                           |
| disponibilidad de sustrato    | **ninguno**  | **no existe**      | —                            |
| depresión farmacológica       | `N`          | no: comparte       | **no: `N` es estático**      |
| lesión neurológica estructural| `N`          | no: comparte       | no (y así debe ser)          |

`F` (`aux.systemic_encephalopathy_burden`) se mueve con la **entrega relativa sola**, como su propia docstring
declara: ni presión, ni SpO2, ni lactato se leen ahí. `N` (`primary_neurologic`) es, en palabras del núcleo, «leído
como sí mismo, nunca escrito por una causa sistémica, **estático en el encuentro**».

De ahí los tres hallazgos que `test_consciousness_channels.py` comprueba sobre las diez corridas migradas:

1. **La depresión farmacológica entra por `N`.** Las dos corridas de opioide llevan su alteración en `N = 0,500`,
   el único canal que **no puede cambiar durante el encuentro** — y es justo la causa más reversible de las cinco
   (naloxona). No es una preferencia: es reversibilidad perdida.
2. **El flujo y el contenido no se distinguen**, porque la entrega es su producto. Las cuatro corridas con
   `F = 1,000` son todas de flujo; el **edema pulmonar, cuyo problema es el contenido, tiene `F = 0,000` y nivel 0**.
3. **El sustrato no tiene canal.** Ningún campo del núcleo lleva glucosa, y la hipoglucemia es una de las tres
   familias cuyas magnitudes viven fuera del digesto (`TD-549`).

**Dónde estaría la doble contabilización**, si se resolviera por el camino corto: `F` lee `delivery_failure` y la
regla del colapso lee **ese mismo** `delivery_failure`. Un candidato de contenido que entrara por `F` movería a la
vez la consciencia y la señal de colapso desde una sola causa. Por eso la tabla de arriba pregunta por el escritor
propio: no es burocracia, es la única forma de no contar dos veces.
"""
from __future__ import annotations

import dataclasses

FLUJO = "flujo"
CONTENIDO = "contenido_de_oxigeno"
SUSTRATO = "disponibilidad_de_sustrato"
FARMACO = "depresion_farmacologica"
ESTRUCTURAL = "lesion_neurologica_estructural"

#: Dónde entra hoy cada fuente, con qué canal la comparte y si puede revertir dentro del encuentro.
CANAL_DE_HOY = {
    FLUJO: {"canal": "F", "escritor_propio": False, "reversible_en_el_encuentro": True},
    CONTENIDO: {"canal": "F", "escritor_propio": False, "reversible_en_el_encuentro": True},
    SUSTRATO: {"canal": None, "escritor_propio": False, "reversible_en_el_encuentro": None},
    FARMACO: {"canal": "N", "escritor_propio": False, "reversible_en_el_encuentro": False},
    ESTRUCTURAL: {"canal": "N", "escritor_propio": False, "reversible_en_el_encuentro": False},
}

#: Las fuentes que **necesitan** escritor propio, con la razón medida. No se escribe ninguno aquí.
NECESITAN_ESCRITOR_PROPIO = {
    CONTENIDO: "entra por la entrega, que es flujo x contenido, asi que no se distingue del flujo; medido: el edema "
               "pulmonar tiene F = 0,000",
    SUSTRATO: "no tiene canal: ningun campo del nucleo lleva glucosa",
    FARMACO: "entra por N, que es estatico en el encuentro, de modo que la causa mas reversible de las cinco es la "
             "unica que no puede revertir",
}

#: La fuente que **no** necesita escritor propio, y por qué.
NO_NECESITA_ESCRITOR_PROPIO = {
    ESTRUCTURAL: "N es exactamente su canal: leido como si mismo, nunca escrito por una causa sistemica y estatico. "
                 "Que sea estatico es correcto aqui y solo aqui.",
}

#: Estado de este análisis. Nada elegido, nada encendido, nada aprobado.
ESTADO = "CANDIDATE_MEASURED_NOT_CHOSEN_PENDING_FACULTY_DECISION"


def canales_del_nucleo():
    """Los dos canales que el núcleo tiene hoy, leídos de su propio código, no declarados aquí."""
    from clinical_core import systemic_consciousness as sc
    return {
        "F": {"campo": sc.STATE_FIELD, "lo_mueve": "delivery_failure", "estatico": False},
        "N": {"campo": "state.N", "lo_mueve": "primary_neurologic_impairment", "estatico": True},
    }


# == la regla del colapso =======================================================================================
#: Las cuatro reglas comparadas, **sin elegir**: la del mínimo es la de hoy y sigue siendo la de hoy.
REGLAS = {
    "min (hoy)": lambda d, p: min(d, p),
    "producto": lambda d, p: d * p,
    "max": lambda d, p: max(d, p),
    "media": lambda d, p: (d + p) / 2.0,
}
REGLA_VIGENTE = "min (hoy)"


def con_testigo(profile, testigo: str = "CENTER_REFERENCE"):
    """El perfil con la Enmienda 2 declarada. Sin esto, `consciousness_level` ni siquiera se puede llamar: el
    atributo `amendment_2` es `None` en las diez corridas publicadas, porque la enmienda está apagada por omisión."""
    from clinical_core import systemic_consciousness as sc
    return dataclasses.replace(profile, amendment_2=sc.WITNESSES[testigo])


def _trayectoria(runner, perfil, horizontes=(300, 240)):
    from clinical_core import integration as ig
    from clinical_core.state import UnresolvedBoundary
    for h in horizontes:
        try:
            return ig.run(runner.anchors, runner.contributors(), h, perfil)
        except UnresolvedBoundary:
            continue
    return None


def componentes_del_colapso(runner, testigo: str = "CENTER_REFERENCE"):
    """Para una corrida: hasta dónde llega cada componente del fallo y qué daría cada regla en su pico.

    Es la medición que responde «¿por qué la entrega no determina la conjunción?»: con el mínimo, lo que **topa** la
    señal es el componente menor, y en las diez corridas ese componente nunca es la entrega.
    """
    from clinical_core import systemic_consciousness as sc
    perfil = con_testigo(runner.profile, testigo)
    t = _trayectoria(runner, perfil)
    if t is None:
        return None
    w = sc.WITNESSES[testigo]
    picos = {k: 0.0 for k in REGLAS}
    entrega = perfusion = 0.0
    manda_perfusion = manda_entrega = 0
    for s in t.states:
        d, p = sc._coordinates(s, runner.anchors, perfil)
        fd, fp = sc.delivery_failure(d, w), sc.perfusion_failure(p, w)
        entrega, perfusion = max(entrega, fd), max(perfusion, fp)
        for k, f in REGLAS.items():
            picos[k] = max(picos[k], f(fd, fp))
        if fp < fd:
            manda_perfusion += 1
        elif fd < fp:
            manda_entrega += 1
    return {
        "fallo_de_entrega_maximo": entrega,
        "fallo_de_perfusion_maximo": perfusion,
        "minutos_que_topa_la_perfusion": manda_perfusion,
        "minutos_que_topa_la_entrega": manda_entrega,
        "pico_por_regla": picos,
    }


def canales_de_la_corrida(runner, testigo: str = "CENTER_REFERENCE"):
    """Para una corrida: hasta dónde llega `F`, cuánto vale `N` y qué nivel alcanza la lectura compuesta."""
    from clinical_core import systemic_consciousness as sc
    perfil = con_testigo(runner.profile, testigo)
    t = _trayectoria(runner, perfil)
    if t is None:
        return None
    return {
        "F_maximo": max(sc.systemic_burden(s) for s in t.states),
        "N": sc.primary_neurologic(t.states[0], runner.anchors),
        "nivel_maximo": max(sc.consciousness_level(s, runner.anchors, perfil) for s in t.states),
    }


# == la frontera del minuto 349 =================================================================================
#: Qué es esa frontera, medido: **es** la regla de colapso, no otra cosa. Cierra el punto 5(b) del punto de control.
FRONTERA = {
    "familia": "gi_bleed",
    "primer_horizonte_que_la_alcanza": 349,
    "ultimo_horizonte_que_corre": 348,
    "la_lanza": "clinical_core/derived.py",
    "es_la_regla_de_colapso": True,
    "por_que": "el gasto efectivo llega a cero con pulso presente y ninguna transicion terminal declarada aplica; los "
               "dos parametros del colapso valen None en el perfil comprometido, asi que el nucleo se detiene en vez "
               "de mostrar un pulso y una presion sin gasto",
}


def frontera_medida(runner):
    """Reproduce la frontera y devuelve su mensaje exacto, sin interpretarlo."""
    from clinical_core import integration as ig
    from clinical_core.state import UnresolvedBoundary
    corrio = fallo = None
    for h in (FRONTERA["ultimo_horizonte_que_corre"], FRONTERA["primer_horizonte_que_la_alcanza"]):
        try:
            ig.run(runner.anchors, runner.contributors(), h, runner.profile)
            corrio = h
        except UnresolvedBoundary as e:
            fallo = (h, str(e))
    return {
        "corrio_hasta": corrio,
        "se_detuvo_en": None if fallo is None else fallo[0],
        "mensaje": None if fallo is None else fallo[1],
        "colapso_declarado": (runner.profile.collapse_output_threshold, runner.profile.collapse_burden_limit),
    }
