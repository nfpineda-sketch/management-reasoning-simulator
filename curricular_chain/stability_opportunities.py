"""Las oportunidades educativas que la estabilidad crea, declaradas contra un contrafáctico almacenado.

*[2026-12-29, punto 10 del mandato: «**Autorizo declarar oportunidades educativas en versiones candidatas de casos
existentes.** Incluye reconocimiento de estabilidad, anticipación de complicaciones, prevención del deterioro,
decisiones de no intervenir, interpretación de ausencia de respuesta y reevaluación. **No exijas que el paciente
empeore para crear una oportunidad educativa. No fuerces un único curso correcto. No atribuyas comprensión clínica
por haber ejecutado una orden adecuada.** El Management Trace debe registrar evidencia; la interpretación de dicha
evidencia y la evaluación docente son capas diferentes.»]*

QUÉ ES ESTO. Un **conjunto sucesor** del publicado el mismo día por el punto 6
(``bank_opportunities``, ``CURR6-BANK-OPPORTUNITIES-1``). No lo corrige, no lo reemplaza y no mueve ninguna de sus
cifras: lo **nombra** en ``SUCCEEDS`` y añade los tipos que ese conjunto no puede expresar. El anterior sigue donde
está, con sus ocho clases y sus conteos publicados intactos.

POR QUÉ HACÍA FALTA UN CONJUNTO NUEVO Y NO UNA EDICIÓN. Medido, no supuesto: de los seis tipos que el punto 10
nombra, **uno no tiene ninguna declaración en todo el repositorio** —la interpretación de la ausencia de
respuesta— y **dos** de los declarados leen su situación con un predicado que exige un observable fuera de su mejor
valor. Editar el conjunto anterior movería los conteos que `docs/PHASE7_BANK_OPPORTUNITIES.md` ya publicó.

LO QUE ESTA CAPA AÑADE, Y ES ESTRUCTURAL. **Una oportunidad cuya situación es la AUSENCIA de un cambio no se puede
evaluar en un minuto suelto.** «Se mantuvo estable», «no se deterioró» y «no respondió» son propiedades de una
trayectoria **y de su contrafáctico**: hacen falta dos cursos del mismo paciente, uno con la conducta y otro sin
ella. Por eso el predicado de este conjunto recibe **dos series** —el brazo y el control— y no una lectura. El
conjunto anterior no podía expresarlos porque su predicado mira un solo minuto de un solo curso.

DE DÓNDE SALE EL MATERIAL, Y QUE NO SE INVENTA NINGUNO. De las veinte trayectorias **ya certificadas y selladas**
de la etapa 3B (`GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`), que el lector docente real carga y
verifica. Ninguna trayectoria se vuelve a jugar y ningún valor clínico de este módulo está escrito a mano: las
lecturas las pasa quien llama, y este módulo sólo declara qué situación las vuelve presentes.

LO QUE NO HACE. No registra ninguna oportunidad en el banco; **ninguna persona docente ha revisado ninguna de
estas declaraciones** y ``REVIEWED`` es ``None`` a propósito, porque esa firma no se escribe desde aquí; ninguna
pantalla la importa; no puntúa; no elige un curso correcto; y **ninguna orden cierra ni abre ninguna de las tres**,
lo cual se comprueba sobre la propia declaración y no se afirma en prosa (``an_order_is_never_the_situation``).

SIN IA, SIN RED Y SIN IMPORTAR NADA PESADO: este módulo importa `opportunity` y nada más.
"""

from __future__ import annotations

from typing import Mapping, Sequence

from . import opportunity

VERSION = "PHASE8-STABILITY-OPPORTUNITIES-1"

#: El conjunto al que sucede. Se **nombra**, no se edita: sus ocho clases y sus conteos publicados no se tocan.
SUCCEEDS = "CURR6-BANK-OPPORTUNITIES-1"

STATUS = "CANDIDATE_VERSIONS_NOT_REGISTERED_IN_THE_BANK"

#: La firma docente, que **no se escribe desde aquí**. `observation_opportunities.verify_block` exige un `reviewed`
#: con quién y cuándo; poner uno sin que exista la revisión sería falsificarla. Es `None` y se dice que lo es.
REVIEWED = None
NOT_REVIEWED = ("ninguna persona docente ha revisado ninguna de estas tres declaraciones: son versiones "
                "candidatas y la firma de revisión no se escribe desde el código")

#: Los seis tipos que el punto 10 nombra, en sus palabras.
POINT_10_TYPES = ("reconocimiento_de_estabilidad", "anticipacion_de_complicaciones", "prevencion_del_deterioro",
                  "decision_de_no_intervenir", "interpretacion_de_ausencia_de_respuesta", "reevaluacion")

#: Dónde queda declarado cada uno de los seis después de este conjunto. Es un mapa de procedencia, no un conteo de
#: cobertura: «declarado» no quiere decir revisado, ni usable con residentes, ni presente en ningún caso.
WHERE_EACH_TYPE_IS_DECLARED = {
    "reconocimiento_de_estabilidad": "ambos: la gravedad en el conjunto anterior, la estabilidad aquí",
    "anticipacion_de_complicaciones": "sólo en el conjunto anterior",
    "prevencion_del_deterioro": "ambos: aquí sobre un caso donde la situación existe de verdad",
    "decision_de_no_intervenir": "sólo en el conjunto anterior",
    "interpretacion_de_ausencia_de_respuesta": "sólo aquí: el conjunto anterior no la declara",
    "reevaluacion": "sólo en el conjunto anterior",
}

#: Las tres que este conjunto declara. Las tres necesitan un contrafáctico y ninguna necesita que el paciente
#: empeore: lo que necesitan es que empeorar **fuera posible**, y el control almacenado es la prueba de que lo era.
CLASSES = ("recognising_stability", "preventing_deterioration", "interpreting_absence_of_response")

#: Lo que las tres tienen en común y el conjunto anterior no podía expresar.
NEEDS_A_COUNTERFACTUAL = ("la situación de las tres es la AUSENCIA de un cambio, y una ausencia sólo se lee contra "
                          "lo que habría pasado: el control almacenado sin ninguna intervención")

#: La frase del punto 10 que esta capa hace cumplir estructuralmente, no en prosa.
AN_ORDER_IS_NOT_UNDERSTANDING = ("una orden es evidencia de que una acción se ejecutó, nunca de que se comprendió: "
                                 "ninguna de estas oportunidades se abre ni se cierra por una orden, y lo que las "
                                 "mueve es siempre la situación del paciente frente a su contrafáctico")

#: Las palabras con que el conjunto sellado marca cada intervención y cada escenario. Se citan, no se reescriben.
UNTREATED_CONTROL = {"gi_bleed_57m": "3B-M-H", "gi_bleed_72f": "3B-F-H"}
RESUSCITATED_ARM = {"gi_bleed_57m": "3B-M-A", "gi_bleed_72f": "3B-F-A"}
VASOPRESSOR_ALONE_ARM = {"gi_bleed_57m": "3B-M-F", "gi_bleed_72f": "3B-F-F"}

#: Los campos de una lectura almacenada que estos predicados leen. Ninguno es un umbral: son comparaciones entre el
#: brazo y su control, o entre un minuto y el primero de la misma serie.
PRESSURE = "sbp"
PERFUSION = "crt_s"
RATE = "hr"
CONSCIOUSNESS = "consciousness"


#: Las raíces con que se busca una orden en la condición de una oportunidad. **Raíces y no conjugaciones**: la
#: primera versión de esta guarda listaba `administra` y su propio control positivo la pilló, porque `administre`
#: no coincidía y una declaración que SÍ se cerraba por una orden pasaba limpia.
ORDER_WORDS = ("orden", "administr", "prescrib", "order")

#: La raíz que se deja FUERA a propósito, y por qué. «Indicar» tiene dos sentidos que no son el mismo: emitir una
#: orden, y estar clínicamente indicada una intervención. Buscarla dispararía sobre «cuando la intervención pasa a
#: estar indicada», que es un cambio del paciente y no una conducta del residente —y es, literalmente, el
#: `closes_when` de la oportunidad de no intervenir ya publicada—. Se declara en vez de adivinarlo.
ORDER_WORD_LEFT_OUT = {"indic": ("«estar indicada» es un estado clínico y «indicar» una orden: la misma raíz para "
                                 "dos cosas distintas, y el sentido clínico es el que aparece en las condiciones "
                                 "legítimas de estas oportunidades")}


class StabilityOpportunityError(ValueError):
    """Material sobre el que esta capa no puede medir. Falla cerrado: nunca devuelve un estado inventado."""


def _reading(series: Sequence[Mapping], index: int) -> Mapping:
    try:
        return series[index]
    except (IndexError, TypeError) as error:
        raise StabilityOpportunityError("una serie vacía no sostiene ninguna situación") from error


def _holds_its_own(arm: Sequence[Mapping]) -> bool:
    """El paciente no ha empeorado en perfusión ni en frecuencia respecto del primer punto de SU PROPIA serie."""
    first, now = _reading(arm, 0), _reading(arm, -1)
    return float(now[PERFUSION]) <= float(first[PERFUSION]) and float(now[RATE]) <= float(first[RATE])


def _control_worsens(control: Sequence[Mapping]) -> bool:
    """El control sin intervención sí empeoró: la prueba de que mantenerse no estaba garantizado."""
    first, now = _reading(control, 0), _reading(control, -1)
    return float(now[PERFUSION]) > float(first[PERFUSION])


def _complication_reached_only_in_the_control(arm: Sequence[Mapping], control: Sequence[Mapping]) -> bool:
    """La complicación que el control alcanza —su nivel de consciencia deja de ser el de llegada— no ocurrió aquí.

    Se compara **igualdad de etiquetas**, nunca un orden: este módulo no declara que un nivel sea peor que otro.
    """
    return (str(_reading(arm, -1)[CONSCIOUSNESS]) == str(_reading(arm, 0)[CONSCIOUSNESS])
            and str(_reading(control, -1)[CONSCIOUSNESS]) != str(_reading(control, 0)[CONSCIOUSNESS]))


def _pressure_answered_and_perfusion_did_not(arm: Sequence[Mapping], control: Sequence[Mapping]) -> bool:
    """La conducta movió la presión y dejó la perfusión **exactamente** donde la dejó no hacer nada."""
    now, against = _reading(arm, -1), _reading(control, -1)
    return float(now[PRESSURE]) > float(against[PRESSURE]) and float(now[PERFUSION]) == float(against[PERFUSION])


DECLARATIONS = {
    "recognising_stability": {
        "case": "gi_bleed_57m",
        "arm": RESUSCITATED_ARM["gi_bleed_57m"],
        "control": UNTREATED_CONTROL["gi_bleed_57m"],
        "declaration": opportunity.declare(
            competency="Reconocer que un paciente que sangra se está manteniendo, y sostener esa lectura",
            situation=("el paciente fue reanimado y su perfusión y su frecuencia no han empeorado desde el primer "
                       "control, mientras la presión sigue cayendo: mantenerse y seguir sangrando conviven, y "
                       "decidir cuál de las dos lecturas gobierna es la competencia"),
            management_alternatives=("leerlo como estable y declarar qué vigilará y con qué frecuencia",
                                     "leerlo como hemorragia compensada y escalar antes de que la presión decida",
                                     "pedir una medición que separe las dos lecturas antes de cambiar la conducta"),
            observable_evidence=("qué signo nombra como el que sostiene la estabilidad, y cuál no",
                                 "si la decisión de mantener la conducta está dicha como decisión",
                                 "si declara el umbral o el plazo que la cambiaría"),
            physiological_capabilities=("presión por la autoridad viva de desarrollo", "relleno capilar",
                                        "frecuencia cardíaca", "consciencia de la sala"),
            observation_limitations=("la estabilidad se lee contra el control almacenado, no contra un paciente "
                                     "que el residente pueda ver dos veces: el contrafáctico existe en el registro "
                                     "y no en la pantalla",
                                     "el estado mental visible viene del motor heredado y no de la presión de la "
                                     "autoridad",
                                     "ningún caso del banco ofrece un paciente que PUDIERA deteriorarse y no lo "
                                     "haga sin tratamiento: aquí lo que se mantiene, se mantiene tratado"),
            requires_deterioration=False,
            appears_when=("en cuanto el control sin intervención empeora y este paciente no: antes de eso no hay "
                          "nada que reconocer, porque mantenerse todavía no distingue a nadie"),
            closes_when=("cuando este paciente empeora en lo mismo en que el control empeoró: la estabilidad que "
                         "había que reconocer dejó de existir. **No** la cierra ninguna orden")),
        "present": lambda arm, control: _holds_its_own(arm) and _control_worsens(control),
        "the_predicate_reads": ("la perfusión y la frecuencia de este paciente no han empeorado desde su primer "
                               "control, y las del control sin intervención sí"),
        "what_the_control_proves": ("que empeorar era posible: el mismo paciente, sin la conducta, pierde perfusión "
                                    "y nivel de consciencia")},

    "preventing_deterioration": {
        "case": "gi_bleed_57m",
        "arm": RESUSCITATED_ARM["gi_bleed_57m"],
        "control": UNTREATED_CONTROL["gi_bleed_57m"],
        "declaration": opportunity.declare(
            competency="Prevenir una complicación que este mismo paciente alcanza si no se actúa",
            situation=("el control sin intervención del mismo paciente deja de estar alerta, y este paciente "
                       "todavía conserva el nivel de consciencia con el que llegó"),
            management_alternatives=("sostener la reanimación ya iniciada y declarar qué vigila para no perderla",
                                     "añadir soporte antes de que la presión obligue",
                                     "declarar el umbral en el que considerará que la prevención falló"),
            observable_evidence=("qué complicación nombra como la que está evitando",
                                 "si la conducta es previa al evento y no posterior",
                                 "si declara el umbral antes de alcanzarlo"),
            physiological_capabilities=("consciencia de la sala", "relleno capilar", "frecuencia cardíaca",
                                        "presión"),
            observation_limitations=("la complicación que se previene es el descenso del nivel de consciencia, que "
                                     "es lo que el control demuestra; la broncoaspiración y el paro siguen sin "
                                     "representarse",
                                     "el nivel de consciencia visible viene del motor heredado y está desacoplado "
                                     "de la presión de la autoridad",
                                     "prevenir se lee contra el control almacenado: el residente no ve las dos "
                                     "ramas"),
            requires_deterioration=False,
            appears_when=("desde el minuto en que el control pierde el nivel de consciencia de llegada y este "
                          "paciente lo conserva"),
            closes_when=("cuando este paciente también lo pierde: ya no hay nada que prevenir. **No** la cierra "
                         "ninguna orden, y darla no la cierra ni la demuestra")),
        "present": lambda arm, control: _complication_reached_only_in_the_control(arm, control),
        "the_predicate_reads": ("el control sin intervención ya no tiene el nivel de consciencia de llegada y este "
                               "paciente sí lo tiene"),
        "what_the_control_proves": ("que la complicación está representada y ocurre de verdad: el control la "
                                    "alcanza en el mismo registro sellado")},

    "interpreting_absence_of_response": {
        "case": "gi_bleed_57m",
        "arm": VASOPRESSOR_ALONE_ARM["gi_bleed_57m"],
        "control": UNTREATED_CONTROL["gi_bleed_57m"],
        "declaration": opportunity.declare(
            competency="Interpretar que la intervención movió el número y no movió al paciente",
            situation=("el vasopresor subió la presión y dejó el relleno capilar exactamente donde lo dejó no "
                       "hacer nada: la ausencia de respuesta de la perfusión es el hallazgo, no un dato que falte"),
            management_alternatives=("leer la presión como respuesta suficiente y mantener la conducta",
                                     "leer la perfusión como la que manda y corregir el volumen y la sangre",
                                     "pedir una medición que separe presión de perfusión antes de decidir"),
            observable_evidence=("si nombra qué esperaba que se moviera y qué se movió de verdad",
                                 "si distingue la presión de la perfusión al justificar lo que hace después",
                                 "si la conducta siguiente se apoya en lo que NO cambió"),
            physiological_capabilities=("presión por la autoridad viva de desarrollo",
                                        "relleno capilar", "frecuencia cardíaca", "frecuencia respiratoria"),
            observation_limitations=("la ausencia de respuesta es exacta en la sala —relleno, frecuencia cardíaca "
                                     "y respiratoria idénticos al control— y el núcleo común no coincide: mueve el "
                                     "relleno y la frecuencia (`TD-350`). Los dos motores no responden, y no "
                                     "responden distinto",
                                     "el encuentro no tiene casilla donde el residente diga qué vio, así que la "
                                     "comparación sólo se cuenta si la escribe (`TD-280`)",
                                     "que un resultado fuera inesperado no está en el registro: lo que se "
                                     "clasifica es la frase del residente (`TD-282`)"),
            requires_deterioration=False,
            appears_when=("en cuanto la presión del brazo supera la del control y el relleno capilar sigue siendo "
                          "el mismo de los dos lados"),
            closes_when=("cuando la perfusión empieza a responder, o cuando la presión deja de estar por encima "
                         "del control: en los dos casos ya no hay ausencia que interpretar. **No** la cierra "
                         "ninguna orden")),
        "present": lambda arm, control: _pressure_answered_and_perfusion_did_not(arm, control),
        "the_predicate_reads": ("la presión del brazo está por encima de la del control y el relleno capilar es "
                               "idéntico en los dos"),
        "what_the_control_proves": ("que la perfusión no respondió a la conducta y no simplemente «no cambió»: el "
                                    "control dice dónde habría estado sin ella, y está en el mismo sitio")},
}


def declared() -> dict:
    """Las tres, sin evaluarlas. Estructura y procedencia; ninguna cifra clínica."""
    return {name: {"case": row["case"], "arm": row["arm"], "control": row["control"],
                   "requires_deterioration": row["declaration"].requires_deterioration,
                   "alternatives": len(row["declaration"].management_alternatives),
                   "evidence": len(row["declaration"].observable_evidence),
                   "limitations": len(row["declaration"].observation_limitations),
                   "reviewed": REVIEWED,
                   "the_predicate_reads": row["the_predicate_reads"],
                   "what_the_control_proves": row["what_the_control_proves"]}
            for name, row in DECLARATIONS.items()}


def evaluate(name: str, arm_series: Sequence[Mapping], control_series: Sequence[Mapping]) -> dict:
    """El estado punto a punto, calculado del curso real y de su contrafáctico.

    Las dos series tienen que venir alineadas y del mismo largo: comparar dos cursos muestreados distinto sería
    introducir muestreo en la medición. Falla cerrado si no lo están.
    """
    row = DECLARATIONS[name]
    arm, control = list(arm_series or ()), list(control_series or ())
    if not arm or len(arm) != len(control):
        raise StabilityOpportunityError(
            f"{name}: hacen falta dos series alineadas y del mismo largo; llegaron {len(arm)} y {len(control)}")
    present, opened = {}, 0
    states = {}
    for index in range(len(arm)):
        here = bool(row["present"](arm[:index + 1], control[:index + 1]))
        present[index] = here
        opened = opened + 1 if here else 0
        states[index] = row["declaration"].state(situation_present=here, steps_open=opened)
    order = sorted(present)
    appeared = tuple(i for n, i in enumerate(order) if present[i] and (n == 0 or not present[order[n - 1]]))
    disappeared = tuple(i for n, i in enumerate(order) if not present[i] and n > 0 and present[order[n - 1]])
    return {"case": row["case"], "arm": row["arm"], "control": row["control"], "points": len(order),
            "present_in": sum(present.values()), "appeared_at": appeared, "disappeared_at": disappeared,
            "states_seen": tuple(sorted(set(states.values()))), "state_by_point": states,
            "the_predicate_reads": row["the_predicate_reads"]}


def an_order_is_never_the_situation() -> dict:
    """Comprueba sobre la propia declaración que ninguna orden abre ni cierra ninguna de las tres.

    No es una afirmación en prosa: lee `appears_when` y `closes_when` de cada declaración y busca en ellos el
    vocabulario de una orden. Un conjunto que fallara aquí estaría atribuyendo comprensión a una acción ejecutada,
    que es lo que el punto 10 prohíbe.
    """
    words = ORDER_WORDS
    offenders = {}
    for name, row in DECLARATIONS.items():
        declaration = row["declaration"]
        for field in ("appears_when", "closes_when"):
            text = str(getattr(declaration, field) or "").lower()
            # «**No** la cierra ninguna orden» nombra la orden para negarla: lo que se busca es que la orden sea la
            # condición, no que la palabra aparezca. Por eso la negación declarada se descuenta antes de mirar.
            stated = text.replace("**no** la cierra ninguna orden", "").replace("no la cierra ninguna orden", "")
            hits = sorted(word for word in words if word in stated)
            if hits:
                offenders[f"{name}.{field}"] = hits
    return {"checked": sorted(DECLARATIONS), "offenders": offenders, "clean": not offenders,
            "searched_for": ORDER_WORDS, "left_out_on_purpose": dict(ORDER_WORD_LEFT_OUT),
            "statement": AN_ORDER_IS_NOT_UNDERSTANDING}


#: Lo que este ciclo **no declara**, con la razón medida de por qué no. Cada entrada es una necesidad de la hoja de
#: ruta, no una oportunidad: declararla exigiría un mecanismo que hoy no existe, y hacerlo sería simular una
#: capacidad inexistente.
NOT_DECLARED = (
    {"type": "reconocimiento_de_estabilidad",
     "on": "un paciente estable por sí mismo, sin tratamiento",
     "why_not": ("ningún caso del banco ofrece un paciente que PUDIERA deteriorarse y no lo haga: medido sobre los "
                 "25 casos que anclan, los 12 que se deterioran lo hacen desde el minuto 0 y los 13 que no, no "
                 "empeoran ningún observable en 240 minutos. Reconocer la estabilidad de quien no puede empeorar "
                 "no observa nada, porque la alternativa no existe"),
     "what_it_would_need": "una familia en la que el deterioro sea condicional y no automático",
     "roadmap": "necesidad de diseño de caso, no de parámetro"},
    {"type": "interpretacion_de_ausencia_de_respuesta",
     "on": "el broncodilatador del asma",
     "why_not": ("su único escritor mueve `aux.mechanics_efficiency` y ningún observable la lee (`TD-600`, "
                 "`TD-607`): la ausencia de respuesta sería un hueco del mapeo y no un hallazgo del paciente"),
     "what_it_would_need": "un contribuyente del broncodilatador con un observable que lo lea",
     "roadmap": "necesidad de mecanismo"},
    {"type": "interpretacion_de_ausencia_de_respuesta",
     "on": "la naloxona del opioide",
     "why_not": ("el piso de consciencia de llegada es irreversible (Enmienda 7) y la frecuencia respiratoria cae "
                 "de 6,0 a 1,8 /min en 240 minutos **sin que se mueva ningún otro observable**: saturación, "
                 "consciencia, presión y relleno quedan exactos. Una ausencia de respuesta leída ahí sería la de "
                 "un modelo sin consecuencias, no la de un paciente"),
     "what_it_would_need": "una consecuencia aguas abajo de la hipoventilación y un piso de llegada reversible",
     "roadmap": "necesidad de mecanismo"},
    {"type": "anticipacion_de_complicaciones",
     "on": "una complicación que llegue a ocurrir en el opioide",
     "why_not": ("la propia declaración publicada lo dice: la broncoaspiración no está representada, así que la "
                 "complicación anticipada no puede ocurrir ni dejar de ocurrir"),
     "what_it_would_need": "la complicación representada, para que anticiparla y prevenirla se distingan",
     "roadmap": "necesidad de mecanismo"},
)


def not_declared() -> tuple:
    """Lo que no se declara y por qué. Decirlo es parte de la entrega: una necesidad, nunca una oportunidad."""
    return NOT_DECLARED


def what_this_does_not_do() -> tuple:
    return ("no registra ninguna oportunidad en el banco: son versiones candidatas de casos existentes",
            "no edita el conjunto anterior ni mueve ninguno de sus conteos publicados: lo nombra en `SUCCEEDS`",
            "no escribe ninguna firma docente: `REVIEWED` es `None` y ninguna de las tres está revisada",
            "ninguna pantalla la importa y nada de esto cambia lo que ve el residente",
            "no puntúa, no ordena y no juzga: los cuatro estados son del encuentro, no del residente",
            "no fuerza un curso correcto: cada una declara tres manejos y ninguno es la respuesta",
            "ninguna orden abre ni cierra ninguna de las tres, y haberla dado no demuestra haber comprendido",
            "no declara ninguna oportunidad que necesite un mecanismo que no existe: ésas van en `NOT_DECLARED`")
