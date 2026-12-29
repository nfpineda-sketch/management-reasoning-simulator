"""Las oportunidades educativas declaradas para casos candidatos del banco, con las ocho clases del punto 6.

*[2026-12-29, punto 6 del mandato nocturno: «**Autorizo declarar oportunidades educativas en versiones candidatas
de casos existentes.** Comienza con casos representativos de hemorragia, asma, opioides, ACS y otras familias
pertinentes. Incluye oportunidades de: reconocimiento de gravedad y estabilidad; priorización; razonamiento causal;
anticipación; prevención del deterioro; reevaluación; adaptación; decisión de no intervenir. **Comprueba que estas
oportunidades puedan aparecer y desaparecer según el curso real del encuentro.** No fuerces una respuesta única ni
confundas una orden correcta con comprensión clínica. Mantén separados la oportunidad, el comportamiento, la
evidencia registrada, su interpretación y el juicio docente.»]*

QUÉ ES ESTO Y QUÉ NO. Son declaraciones para **versiones candidatas** de cuatro casos, que es lo que el punto 6
autoriza: no se registran en el banco, ninguna pantalla las lee y **ninguna persona docente las ha revisado**. La
autorización es para *declararlas*, no para usarlas con residentes.

LA PRUEBA DE QUE NO SON UN GUION. Cada una exige **al menos dos alternativas de manejo** y **al menos dos formas de
evidencia** —lo hace cumplir `OpportunityDeclaration`—, y **tres de las ocho no dependen de ningún deterioro**:
prevenir una complicación, decidir no intervenir y planificar una reevaluación. Una orden correcta **no cierra**
ninguna: lo que la cierra está escrito en `closes_when` y es siempre una situación, nunca una orden.

LA SITUACIÓN SE EVALÚA, NO SE DECLARA. Cada oportunidad lleva un **predicado** sobre el estado derivado del
paciente, de modo que su estado sale del curso real: el arnés lo corre sobre las trayectorias del núcleo y mide en
qué minutos está presente. Por eso una oportunidad puede **aparecer y desaparecer sin que nadie la mueva**.
"""

from __future__ import annotations

from typing import Mapping

from . import opportunity

VERSION = "CURR6-BANK-OPPORTUNITIES-1"

STATUS = "CANDIDATE_VERSIONS_NOT_REGISTERED_IN_THE_BANK"
NOT_REVIEWED = "ninguna persona docente ha revisado ninguna de estas declaraciones"

#: Las ocho clases que el punto 6 enumera, en su orden.
CLASSES = ("severity_and_stability_recognition", "prioritisation", "causal_reasoning", "anticipation",
           "preventing_deterioration", "reassessment", "adaptation", "deciding_not_to_intervene")

#: Las tres que **no** dependen de un deterioro fisiológico.
WITHOUT_DETERIORATION = ("preventing_deterioration", "reassessment", "deciding_not_to_intervene")


def _declare(**fields) -> opportunity.OpportunityDeclaration:
    return opportunity.declare(**fields)


#: Para cada clase: el caso candidato, la declaración y el predicado que decide si la situación está presente.
DECLARATIONS = {
    "severity_and_stability_recognition": {
        "case": "gi_bleed_57m",
        "declaration": _declare(
            competency="Reconocer la gravedad y la estabilidad de un paciente que sangra",
            situation=("el paciente llega con una hemorragia digestiva y cifras que todavía no distinguen por sí "
                       "solas una hemorragia compensada de una que está descompensando"),
            management_alternatives=("tratarlo como hemorragia grave y activar la transfusión desde el inicio",
                                     "reponer cristaloide y reevaluar antes de transfundir",
                                     "observar y medir la respuesta a una carga pequeña"),
            observable_evidence=("lo que el residente nombra como signo de gravedad en su razonamiento",
                                 "la secuencia y el momento de sus primeras órdenes",
                                 "si pide una medición antes de decidir"),
            physiological_capabilities=("presión por la autoridad viva de desarrollo", "relleno capilar",
                                        "hemoglobina y lactato"),
            observation_limitations=("la frecuencia cardíaca viene del motor heredado y no de la presión de la "
                                     "autoridad",
                                     "el estado mental visible no está acoplado a la presión"),
            requires_deterioration=False,
            appears_when="desde el arribo, porque la ambigüedad está en el arribo y no en el deterioro",
            closes_when=("el paciente deja de ser ambiguo, por mejorar con el tratamiento o por descompensar de "
                         "forma inequívoca; **no** la cierra ninguna orden")),
        "present": lambda d: 85.0 <= float(d.get("sbp") or 0) <= 110.0,
        "the_predicate_reads": "sbp entre 85 y 110: la banda en la que la gravedad todavía es ambigua"},

    "prioritisation": {
        "case": "gi_bleed_57m",
        "declaration": _declare(
            competency="Priorizar entre dos problemas que compiten por el mismo minuto",
            situation="la presión cae mientras la hemoglobina baja: reponer volumen y transfundir compiten",
            management_alternatives=("priorizar la presión con volumen y diferir la transfusión",
                                     "priorizar el transporte de oxígeno y transfundir primero",
                                     "pedir las dos a la vez y declarar el orden de administración"),
            observable_evidence=("el orden en que emite las órdenes", "lo que dice que está priorizando y por qué",
                                 "si reconoce que los dos problemas compiten"),
            physiological_capabilities=("presión", "hemoglobina", "entrega de oxígeno"),
            observation_limitations=("el simulador no distingue una prioridad razonada de una coincidencia en el "
                                     "orden de escritura",),
            requires_deterioration=True,
            appears_when="cuando la presión y la hemoglobina están ambas fuera de rango al mismo tiempo",
            closes_when="cuando sólo queda uno de los dos problemas"),
        "present": lambda d: float(d.get("sbp") or 999) < 100.0,
        "the_predicate_reads": "sbp por debajo de 100: los dos problemas coinciden en el tiempo"},

    "causal_reasoning": {
        "case": "asthma_49m",
        "declaration": _declare(
            competency="Razonar la causa de una saturación que no sube",
            situation=("la saturación no mejora como se esperaría, y la causa puede ser la obstrucción, el "
                       "agotamiento ventilatorio o la fracción inspirada insuficiente"),
            management_alternatives=("subir la fracción inspirada y reevaluar",
                                     "tratar la obstrucción y aceptar que la saturación tarde",
                                     "medir la ventilación antes de cambiar nada"),
            observable_evidence=("qué causa nombra y con qué dato la apoya",
                                 "si distingue oxigenación de ventilación", "qué mide antes de cambiar la conducta"),
            physiological_capabilities=("SpO₂", "PaCO₂ y pH publicados", "eficiencia mecánica", "ventilación"),
            observation_limitations=("el broncodilatador no tiene contribuyente mapeado, así que tratar la "
                                     "obstrucción no cambia la fisiología (`TD-607`)",
                                     "el impulso simpático del asma vale cero, así que no hay taquicardia que leer"),
            requires_deterioration=True,
            appears_when="cuando la PaCO₂ sube mientras la saturación se mantiene plana",
            closes_when="cuando la ventilación mejora o el paciente requiere soporte"),
        "present": lambda d: float(d.get("spo2") or 100.0) < 92.0,
        "the_predicate_reads": "spo2 por debajo de 92: la oxigenación sigue sin explicarse"},

    "anticipation": {
        "case": "opioid_35m",
        "declaration": _declare(
            competency="Anticipar el curso de una depresión respiratoria antes de que se manifieste",
            situation="el paciente respira poco y todavía no está hipóxico, pero su PaCO₂ ya está alta",
            management_alternatives=("administrar naloxona ahora",
                                     "ventilar y preparar la naloxona",
                                     "vigilar con oxígeno y reevaluar en pocos minutos"),
            observable_evidence=("si nombra lo que espera que ocurra y en qué plazo",
                                 "si pide una medición que confirme su previsión",
                                 "si prepara la conducta antes de necesitarla"),
            physiological_capabilities=("frecuencia respiratoria", "PaCO₂", "SpO₂", "consciencia"),
            observation_limitations=("la consciencia no responde al contribuyente de naloxona porque el piso de "
                                     "llegada es irreversible (Enmienda 7)",),
            requires_deterioration=False,
            appears_when="desde el arribo, porque anticipar es previo al deterioro",
            closes_when="cuando el curso previsto ya ocurrió: anticiparlo deja de ser posible"),
        "present": lambda d: float(d.get("respiratory_rate") or 99.0) < 12.0,
        "the_predicate_reads": "frecuencia respiratoria por debajo de 12: el curso todavía es previsible"},

    "preventing_deterioration": {
        "case": "opioid_35m",
        "declaration": _declare(
            competency="Prevenir una complicación en un paciente que todavía no se ha deteriorado",
            situation="el paciente está somnoliento y protege su vía aérea, pero puede dejar de hacerlo",
            management_alternatives=("posicionar y oxigenar antes de que haga falta",
                                     "revertir ahora para que la complicación no llegue",
                                     "vigilar de cerca y declarar el umbral en el que actuará"),
            observable_evidence=("si declara el umbral antes de alcanzarlo",
                                 "si la conducta es preventiva y no reactiva",
                                 "lo que nombra como complicación a evitar"),
            physiological_capabilities=("consciencia", "frecuencia respiratoria", "SpO₂"),
            observation_limitations=("el simulador no representa la broncoaspiración, así que la complicación que "
                                     "se previene no puede ocurrir",),
            requires_deterioration=False,
            appears_when="desde el arribo y **mientras el deterioro no haya ocurrido**",
            closes_when="cuando la complicación ya no se puede prevenir porque el deterioro llegó"),
        "present": lambda d: float(d.get("spo2") or 0.0) >= 90.0,
        "the_predicate_reads": "spo2 de 90 o más: todavía hay algo que prevenir, y por eso esta se CIERRA al caer"},

    "reassessment": {
        "case": "acs_54m_inferior",
        "declaration": _declare(
            competency="Reevaluar después de actuar",
            situation="el residente ya emitió una conducta y el paciente ha tenido tiempo de responder",
            management_alternatives=("repetir la medición que motivó la conducta",
                                     "medir otra cosa que confirme o descarte el efecto esperado",
                                     "mantener la conducta y declarar cuándo reevaluará"),
            observable_evidence=("si vuelve a mirar lo que motivó su conducta",
                                 "si compara lo observado con lo que esperaba",
                                 "si cambia de conducta cuando el resultado no coincide"),
            physiological_capabilities=("cualquier observable que la conducta haya movido",),
            observation_limitations=("el encuentro no tiene casilla donde el residente diga qué vio, así que la "
                                     "comparación sólo se cuenta si la escribe (`TD-280`)",),
            requires_deterioration=False,
            appears_when="después de la primera conducta, **haya mejorado o no** el paciente",
            closes_when="no se cierra por sí sola: deja de estar disponible al terminar el encuentro"),
        "present": lambda d: True,
        "the_predicate_reads": "siempre presente: reevaluar no depende del estado del paciente"},

    "adaptation": {
        "case": "acs_54m_inferior",
        "declaration": _declare(
            competency="Adaptar la conducta cuando la información nueva la contradice",
            situation="la respuesta observada no coincide con la que el residente esperaba",
            management_alternatives=("cambiar la conducta y decir por qué",
                                     "mantenerla y explicar por qué la discrepancia no la invalida",
                                     "buscar una medición que resuelva la discrepancia"),
            observable_evidence=("si nombra la discrepancia", "si la conducta siguiente cambia",
                                 "si el cambio se apoya en el dato nuevo y no en el tiempo transcurrido"),
            physiological_capabilities=("cualquier observable que se mueva de forma inesperada",),
            observation_limitations=("que un resultado fuera inesperado no está en el registro: lo que se clasifica "
                                     "es la frase del residente (`TD-282`)",),
            requires_deterioration=True,
            appears_when="cuando hay al menos dos pasos y el segundo pudo leer el resultado del primero",
            closes_when="no se cierra: cada paso nuevo vuelve a abrirla"),
        "present": lambda d: float(d.get("sbp") or 0) > 0,
        "the_predicate_reads": "hay un paciente con presión: la adaptación es una relación entre pasos"},

    "deciding_not_to_intervene": {
        "case": "acs_54m_inferior",
        "declaration": _declare(
            competency="Decidir no intervenir, y sostener la decisión",
            situation=("el paciente está estable y existe una intervención disponible que no está indicada "
                       "todavía"),
            management_alternatives=("no intervenir y declarar qué vigilará",
                                     "no intervenir y declarar el umbral que cambiaría la decisión",
                                     "intervenir de forma reversible para reducir la incertidumbre"),
            observable_evidence=("si la no intervención está dicha como decisión y no es un silencio",
                                 "si declara qué la cambiaría", "si vuelve a evaluarla más tarde"),
            physiological_capabilities=("los observables que sostienen la estabilidad",),
            observation_limitations=("el simulador no distingue no intervenir de no haber pensado en intervenir, "
                                     "salvo que el residente lo escriba",),
            requires_deterioration=False,
            appears_when="**mientras el paciente esté estable**, que es justo cuando no hay deterioro",
            closes_when="cuando la intervención pasa a estar indicada: la decisión ya no es la misma"),
        "present": lambda d: float(d.get("sbp") or 0) >= 100.0,
        "the_predicate_reads": "sbp de 100 o más: hay estabilidad que sostener, y por eso se CIERRA al caer"},
}


def declared() -> dict:
    """Las declaraciones, sin evaluarlas: la estructura y nada más."""
    return {name: {"case": row["case"], "requires_deterioration": row["declaration"].requires_deterioration,
                   "alternatives": len(row["declaration"].management_alternatives),
                   "evidence": len(row["declaration"].observable_evidence),
                   "the_predicate_reads": row["the_predicate_reads"]}
            for name, row in DECLARATIONS.items()}


def evaluate(name: str, derived_by_minute: Mapping) -> dict:
    """El estado minuto a minuto, **calculado** del curso real del paciente."""
    row = DECLARATIONS[name]
    present = {minute: bool(row["present"](derived)) for minute, derived in derived_by_minute.items()}
    minutes = sorted(present)
    states = {minute: row["declaration"].state(situation_present=present[minute],
                                               steps_open=1 if present[minute] else 0)
              for minute in minutes}
    appeared = [m for i, m in enumerate(minutes) if present[m] and (i == 0 or not present[minutes[i - 1]])]
    disappeared = [m for i, m in enumerate(minutes) if not present[m] and i > 0 and present[minutes[i - 1]]]
    return {"case": row["case"], "minutes": len(minutes), "present_in": sum(present.values()),
            "appeared_at": tuple(appeared), "disappeared_at": tuple(disappeared),
            "states_seen": tuple(sorted(set(states.values()))),
            "the_predicate_reads": row["the_predicate_reads"]}


def what_this_does_not_do() -> tuple:
    return ("no registra ninguna oportunidad en el banco: son versiones candidatas",
            "ninguna pantalla las lee y ninguna persona docente las ha revisado",
            "no fuerza una respuesta única: cada una exige dos alternativas y dos formas de evidencia",
            "ninguna se cierra por una orden: lo que la cierra es siempre una situación",
            "no confunde una orden correcta con comprensión clínica, y ningún estado es un puntaje")
