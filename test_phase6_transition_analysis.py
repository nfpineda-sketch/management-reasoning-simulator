"""Si `phase6_mechanisms` es una infraestructura experimental **transitoria** o un segundo motor permanente.

POR QUÉ EXISTE. El punto 3 del mandato del 2026-12-28 lo dice con todas sus letras: «El paquete `phase6_mechanisms`
debe ser una infraestructura experimental transitoria, no un segundo motor permanente». Eso es un requisito, y un
requisito que nadie mide se incumple sin que se note. Un paquete de mecanismos candidatos se convierte en un segundo
motor por acumulación, no por decisión: basta que crezca, que la aplicación empiece a leerlo y que nadie sepa qué
condición lo retiraría.

QUÉ HACE. Responde cuatro preguntas con evidencia del árbol, por AST y por lectura de fuentes, nunca por impresión:

1. **¿Lo alcanza la aplicación?** Un segundo motor es, antes que nada, uno que corre. Se mide sobre el MISMO cierre
   de importaciones que `test_integration_distance_analysis`, reutilizado y no rehecho.
2. **¿Escribe estado?** Un motor escribe; una capa de lectura calcula. Se mide si algún módulo emite `ChannelDelta`,
   que es la única forma de escribir un canal del núcleo.
3. **¿A qué enmienda pertenece cada mecanismo?** Un candidato sin enmienda nombrada es un candidato que se queda.
   Cada módulo declara su destino, sus canales y qué le falta para ser promovible.
4. **¿Qué lo retira?** El criterio de retiro de cada módulo, explícito. «Transitorio» sin criterio de retiro es
   permanente con otro nombre.

QUÉ NO HACE. No promueve nada, no abre ninguna enmienda, no edita `clinical_core/` y no declara ningún mecanismo
validado. Sólo lee. Que un mecanismo sea promovible **técnicamente** no dice que su magnitud esté elegida ni que su
fisiología esté validada clínicamente: son tres cosas distintas y el proyecto las mantiene separadas.
"""
from __future__ import annotations

import ast
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PAQUETE = "phase6_mechanisms"

#: El destino de cada mecanismo candidato: la enmienda del núcleo que lo contendría, los canales que tocaría y qué
#: le falta HOY para ser promovible. Una fila por módulo; un módulo sin fila es un módulo que nadie sabe dónde va, y
#: eso es exactamente lo que convierte una capa transitoria en permanente.
#:
#: `blocked_by` es lo que falta para PROMOVER, no para funcionar: los mecanismos ya corren. Y `needs_a_magnitude`
#: dice si la promoción exigiría elegir un número que hoy nadie eligió, que es una decisión clínica y no técnica.
DESTINATIONS: dict = {
    "arrival_deficit": {
        "amendment": "AMENDMENT_6_ARRIVAL_STATE",
        "what": "el déficit de volumen y la deuda previos al encuentro, declarados por el caso",
        "channels": ("V", "L"),
        "needs_a_magnitude": True,
        "blocked_by": ("ningún caso del banco declara su estado de llegada: sin entrada, el mecanismo queda mudo",
                       "la severidad de llegada es una decisión clínica agrupada para revisión (D0)"),
        "retired_when": "el núcleo lee el déficit declarado y las variantes del banco lo declaran",
    },
    "bradycardia": {
        "amendment": "AMENDMENT_6_CONDUCTION",
        "what": "potasio, conducción, ritmo y reserva cronotrópica utilizable",
        "channels": ("K", "N"),
        "needs_a_magnitude": True,
        "blocked_by": ("el bloqueo farmacológico de dos casos es un candidato de la capa, no un dato del banco",
                       "el efecto del calcio sobre la conducción es una decisión clínica no tomada",
                       "tres de los cuatro casos no declaran potasio"),
        "retired_when": "un módulo del núcleo escribe `Channel.K` y la conducción sale de esta capa",
    },
    "collapse": {
        "amendment": "AMENDMENT_6_CIRCULATORY_COLLAPSE",
        "what": "la frontera del colapso circulatorio, compuesta y no categórica",
        "channels": ("V", "P"),
        "needs_a_magnitude": True,
        "blocked_by": ("la regla del colapso está apagada por omisión y 0 de 10 casos la declaran (`PHASE5_SEVENTH_FAMILY`)",
                       "las fronteras observadas son resultados experimentales, no clínicamente validados"),
        "retired_when": "la regla del colapso del núcleo se enciende con casos que la declaren",
    },
    "consciousness": {
        "amendment": "AMENDMENT_6_CONSCIOUSNESS",
        "what": "la composición de causas independientes de deterioro de consciencia",
        "channels": ("N",),
        "needs_a_magnitude": False,
        "blocked_by": ("`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta",
                       "conviven tres lecturas de consciencia y el canal neurológico compartido vale cero"),
        "retired_when": "el núcleo compone las causas de consciencia y las tres lecturas se unifican",
    },
    "haemorrhage": {
        "amendment": "AMENDMENT_6_HAEMORRHAGE",
        "what": "la pérdida de sangre y su relación con la presión, separadas",
        "channels": ("V", "HB"),
        "needs_a_magnitude": False,
        "blocked_by": ("la divergencia de transfusión entre motores sigue abierta (etapa 3B)",),
        "retired_when": "el núcleo deriva la pérdida y los dos motores convergen bajo transfusión",
    },
    "membrane_excitability": {
        "amendment": "AMENDMENT_6_CONDUCTION",
        "what": ("la distancia reposo↔umbral: el potasio mueve el reposo, el calcio mueve el umbral. Va en la MISMA "
                 "enmienda que la conducción porque es su sustrato, no un mecanismo aparte"),
        "channels": ("K", "N"),
        "needs_a_magnitude": True,
        "blocked_by": ("hay DOS lecturas de cuánto deteriora el potasio la conducción —la rampa ya publicada y esta "
                       "membrana— y divergen; `TWO_READINGS_OF_THE_SAME_QUANTITY.chosen` es None",
                       "ningún testigo de la membrana llega a bloqueo completo en el límite del canal (9,0 mmol/L), "
                       "y un potasio de 9,0 sí puede producirlo: corregirlo exige elegir una magnitud",
                       "las cuatro magnitudes (pendiente del reposo, inicio, desplazamiento del umbral, duración del "
                       "calcio) son candidatos con tres testigos y ninguno elegido"),
        "retired_when": ("una decisión clínica elige una de las dos lecturas del potasio y el núcleo escribe "
                         "`Channel.K` con la membrana como sustrato de la conducción"),
    },
    "lactate": {
        "amendment": "AMENDMENT_6_LACTATE",
        "what": "basal fisiológica, exceso previo, producción actual, deuda y aclaramiento, separados",
        "channels": ("L",),
        "needs_a_magnitude": True,
        "blocked_by": ("la basal común elevada es una decisión clínica NO tomada (mandato del 2026-12-28)",
                       "la fórmula heredada no debe constituir la referencia fisiológica"),
        "retired_when": "el núcleo integra la concentración completa y la fórmula heredada deja de ser referencia",
    },
    "obstructed_source": {
        "amendment": "AMENDMENT_6_SOURCE_CONTROL",
        "what": "fuente obstruida, logística de la intervención y recuperación posterior, separadas",
        "channels": (),
        "needs_a_magnitude": True,
        "blocked_by": ("los perfiles de logística hospitalaria son sintéticos explícitos, sin caracterización verificada",
                       "no hay recuperación inmediata y el curso posterior exige magnitudes"),
        "retired_when": "existe una caracterización institucional verificada y el núcleo modela la fuente",
    },
    "thoracic_haemorrhage": {
        "amendment": "AMENDMENT_6_THORACIC",
        "what": "pérdida sanguínea, reexpansión pulmonar, control de la fuente y recuperación, distinguidos",
        "channels": ("V", "W"),
        "needs_a_magnitude": True,
        "blocked_by": ("el residual torácico NO se adopta: ninguna de las tres magnitudes (mandato del 2026-12-28)",
                       "las fronteras de arresto son resultados experimentales, no clínicamente validados"),
        "retired_when": "una decisión docente elige el residual y el núcleo modela el hemotórax",
    },
}

#: Lo que, medido, haría de esta capa un segundo motor. Cada uno se comprueba; ninguno se declara.
WHAT_WOULD_MAKE_IT_AN_ENGINE: tuple = (
    "que una pantalla de la aplicación lo alcance por importaciones",
    "que escriba estado: que emita un `ChannelDelta` y por tanto compita con el núcleo",
    "que un mecanismo no tenga enmienda de destino nombrada",
    "que un mecanismo no tenga criterio de retiro",
    "que recalcule física que el núcleo ya calcula, en vez de leerla",
)


def modules() -> list:
    """Los módulos del paquete, sin `__init__`. Derivados del árbol, no de una lista escrita a mano."""
    return sorted(p.stem for p in (AQUI / PAQUETE).glob("*.py") if p.stem != "__init__")


def _source(nombre: str) -> str:
    return (AQUI / PAQUETE / f"{nombre}.py").read_text(encoding="utf-8")


def writes_state() -> dict:
    """Qué módulos ESCRIBEN estado. Un `ChannelDelta` construido es la única forma de escribir un canal del núcleo.

    Se mide por AST —una llamada a `ChannelDelta(...)`— y no por la mención del nombre, porque un módulo puede
    nombrarlo en una docstring sin construir ninguno.
    """
    salida = {}
    for nombre in modules():
        arbol = ast.parse(_source(nombre))
        construye = [n for n in ast.walk(arbol)
                     if isinstance(n, ast.Call)
                     and ((isinstance(n.func, ast.Name) and n.func.id == "ChannelDelta")
                          or (isinstance(n.func, ast.Attribute) and n.func.attr == "ChannelDelta"))]
        salida[nombre] = len(construye)
    return salida


def imports_the_core() -> dict:
    """Qué módulos IMPORTAN `clinical_core`, por AST y no por mención.

    La distinción importa: dos de los ocho nombran el núcleo en su docstring para decir que NO lo tocan, y contar la
    mención los habría contado como lectores. Un import es un hecho del árbol; una mención es prosa.
    """
    salida = {}
    for nombre in modules():
        arbol = ast.parse(_source(nombre))
        nombres = set()
        for n in ast.walk(arbol):
            if isinstance(n, ast.Import):
                nombres.update(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                nombres.add(n.module)
        salida[nombre] = sorted(m for m in nombres if m == "clinical_core" or m.startswith("clinical_core."))
    return salida


def reached_by_the_application() -> dict:
    """Si alguna pantalla real alcanza el paquete, sobre el MISMO cierre de importaciones que mide la distancia.

    Se reutiliza `test_integration_distance_analysis`: dos medidores del mismo grafo se contradecirían, y la regla
    del proyecto es señalar una contradicción, no crear una tercera versión.
    """
    import test_integration_distance_analysis as dist
    alcanzado = {}
    for pantalla in dist.pantallas():
        cierre = dist._cierre(pantalla)
        tocan = sorted(m for m in cierre if m == PAQUETE or m.startswith(f"{PAQUETE}."))
        if tocan:
            alcanzado[pantalla] = tocan
    return alcanzado


def destinations() -> dict:
    """El destino de cada módulo del árbol. Un módulo sin fila sale como `None`: eso es un hallazgo, no un vacío."""
    return {nombre: DESTINATIONS.get(nombre) for nombre in modules()}


def amendments() -> dict:
    """Las enmiendas que la promoción abriría, con los módulos de cada una. Independientes por construcción."""
    salida: dict = {}
    for nombre, fila in destinations().items():
        if fila is None:
            continue
        salida.setdefault(fila["amendment"], []).append(nombre)
    return {k: sorted(v) for k, v in sorted(salida.items())}


def promotable_today() -> dict:
    """Qué podría promoverse hoy y qué no, y POR QUÉ. Nada se promueve aquí: esto sólo lo hace decidible.

    Un mecanismo es promovible **técnicamente** cuando nada le falta de lo que esta capa puede resolver. Que lo sea
    no dice que su magnitud esté elegida ni que su fisiología esté validada: `needs_a_magnitude` y la validación
    clínica son otras dos cosas, y las tres se informan por separado.
    """
    salida = {}
    for nombre, fila in destinations().items():
        if fila is None:
            salida[nombre] = {"promotable": False, "why": ("sin enmienda de destino declarada",)}
            continue
        salida[nombre] = {
            "promotable": not fila["blocked_by"],
            "why": fila["blocked_by"],
            "needs_a_magnitude": fila["needs_a_magnitude"],
            "amendment": fila["amendment"],
            "retired_when": fila["retired_when"],
            "clinically_validated": False,
        }
    return salida


def transition_problems() -> list:
    """Los problemas de transitoriedad, medidos. Lista vacía = la capa sigue siendo transitoria.

    Cada problema nombra lo que lo causó y qué habría que hacer. Esta función es la que una prueba usa como guarda:
    si algún día la aplicación lee el paquete, o un módulo escribe estado, o alguien añade un mecanismo sin destino,
    la guarda se pone roja y el incumplimiento se ve el mismo día, no tres meses después.
    """
    problemas = []
    for pantalla, tocan in sorted(reached_by_the_application().items()):
        problemas.append(f"REACHED_BY_THE_APPLICATION: {pantalla} alcanza {', '.join(tocan)}")
    for nombre, cuantos in sorted(writes_state().items()):
        if cuantos:
            problemas.append(f"WRITES_STATE: {nombre} construye {cuantos} ChannelDelta; una capa de lectura no escribe")
    for nombre, fila in sorted(destinations().items()):
        if fila is None:
            problemas.append(f"NO_DESTINATION: {nombre} no declara enmienda de destino")
        elif not fila.get("retired_when"):
            problemas.append(f"NO_RETIREMENT_CRITERION: {nombre} no declara qué lo retiraría")
    sobran = sorted(set(DESTINATIONS) - set(modules()))
    for nombre in sobran:
        problemas.append(f"DESTINATION_WITHOUT_A_MODULE: {nombre} tiene fila y no existe en el árbol")
    return problemas


def summary() -> dict:
    """Todo junto, para informar sin recalcularlo."""
    return {
        "package": PAQUETE,
        "modules": modules(),
        "reached_by_the_application": reached_by_the_application(),
        "writes_state": writes_state(),
        "imports_the_core": imports_the_core(),
        "amendments": amendments(),
        "promotable_today": promotable_today(),
        "problems": transition_problems(),
        "what_would_make_it_an_engine": WHAT_WOULD_MAKE_IT_AN_ENGINE,
        "this_is_not": ("una promoción", "una enmienda abierta", "una validación clínica",
                        "una eleccion de magnitud"),
    }
