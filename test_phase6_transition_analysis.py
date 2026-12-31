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
    "consciousness_recovery": {
        "amendment": "AMENDMENT_9_CONSCIOUSNESS_RECOVERY",
        "what": "los cuatro momentos de la recuperación —causa corregida, fisiología recuperada, función observable "
                "recuperada y lesión estructural que persiste— y la recaída por una corrección que termina antes "
                "que la causa",
        "channels": ("N",),
        "needs_a_magnitude": True,
        "blocked_by": ("la constante de tiempo de la RECUPERACIÓN no está publicada para ninguna de las cinco "
                       "causas, mientras que la de la PÉRDIDA sí lo está (unos 8 s tras el último latido): la "
                       "asimetría es del estado del conocimiento y no del modelo",
                       "los tres candidatos comparables difieren entre sí por casi dos órdenes de magnitud, así que "
                       "elegir uno no es calibración sino una decisión docente"),
        "retired_when": "el núcleo descarga la carga reversible con una constante que una decisión docente eligió, "
                        "y la recaída se deriva de las dos duraciones en vez de esta capa",
    },
    "intravascular_balance": {
        "amendment": "AMENDMENT_8_INTRAVASCULAR_BALANCE",
        "what": "las cinco piezas del volumen intravascular en una sola cuenta: el déficit de llegada, la pérdida "
                "persistente, la reposición, el relleno transcapilar y el control de la fuente, que no es un "
                "término sino el que CORTA el de la pérdida",
        "channels": ("V", "Hb"),
        "needs_a_magnitude": False,
        "blocked_by": ("tres de las cinco piezas están fuera del núcleo y las bloquea `ML_EQ_PER_ML_LOST`, una "
                       "magnitud provisional que nadie eligió (TD-585)",
                       "ningún caso del banco declara su déficit de llegada, así que ese término vale cero por "
                       "falta de entrada y no por falta de mecanismo (TD-586)"),
        "retired_when": "el núcleo lleva la cuenta completa y el banco declara el déficit de llegada de al menos "
                        "un caso, de modo que los cinco términos se ejerciten sobre un paciente real",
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
        salida[nombre] = names_imported_in(_source(nombre))
    return salida


def names_imported_in(fuente: str) -> list:
    """Los nombres de `clinical_core` que una fuente importa, estática o dinámicamente.

    2026-12-29 (`FD-GREEN-18`), guarda ESTRECHADA. Desde que el paquete usa `importlib` --`intravascular_balance`
    alcanza `trauma_hemorrhage` y `phase6_mechanisms.haemorrhage` por ahí-- un `import` estático ya no es la única
    forma de llegar al núcleo, y un detector que sólo lea `ast.Import` se puede esquivar sin querer. Se lee también
    la llamada `importlib.import_module("...")` con literal. Medido sobre el árbol de hoy esto **no mueve ninguna
    cifra**: ningún módulo alcanza el núcleo por esa vía. La guarda existe para el día que alguno lo haga.
    """
    arbol = ast.parse(fuente)
    nombres = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            nombres.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            nombres.add(n.module)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "import_module":
            for arg in n.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    nombres.add(arg.value)
    return sorted(m for m in nombres if m == "clinical_core" or m.startswith("clinical_core."))


def imports_the_core_dynamically() -> dict:
    """Los módulos que alcanzan el núcleo SÓLO por `importlib`, que es lo que un `import` estático no delata."""
    salida = {}
    for nombre in modules():
        fuente = _source(nombre)
        arbol = ast.parse(fuente)
        estaticos = set()
        for n in ast.walk(arbol):
            if isinstance(n, ast.Import):
                estaticos.update(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                estaticos.add(n.module)
        solo_dinamicos = [m for m in names_imported_in(fuente) if m not in estaticos]
        if solo_dinamicos:
            salida[nombre] = solo_dinamicos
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


# -- Qué puede tocar del núcleo una etapa de enmienda declarada, y qué no puede tocar nadie ----------------------
#: 2026-12-28, apertura de la Enmienda 6. Hasta hoy tres guardas decían, sobre el diff, «no se tocó `clinical_core/`»,
#: y era cierto porque ninguna de esas líneas abría una enmienda. Abrirla SÍ edita el núcleo, y por el único camino
#: que el linaje admite: una etapa nueva que declara sus propios archivos y DECLARA las inserciones que hizo en los
#: comunes, de modo que su predecesora se reconstruye byte a byte. Aflojar la guarda a «el núcleo puede tocarse»
#: perdería lo que protegía; lo que se hace es ESTRECHARLA: puede tocarse exactamente lo que la etapa activa declara
#: y nada más, y el lector y el motor heredado siguen prohibidos sin excepción.
#:
#: Así, un archivo del núcleo editado fuera de la declaración de la etapa sigue poniendo las tres guardas rojas, que
#: es el defecto real que vigilaban.
NEVER_TOUCHED = ("family_parser.py", "active_order_context.py", "family_engine.py", "clinical_cases.py",
                 "runtime_pressure_snapshot.py", "runtime_tone_snapshot.py")


def core_files_the_active_stage_declares() -> tuple:
    """Los archivos de `clinical_core/` que la etapa ACTIVA del linaje declara como suyos o como insertados."""
    from test_core_stage import NEWEST as newest
    declarados = set(getattr(newest, "OWN", ())) | set(getattr(newest, "REVERSAL", {}))
    return tuple(sorted(name for name in declarados if name.startswith("clinical_core/")))


def undeclared_edits(touched, *, forbidden=NEVER_TOUCHED) -> list:
    """Lo que el diff toca y NO puede tocar: el núcleo fuera de lo que la etapa activa declara, más lo intocable.

    Devuelve la lista de rutas culpables, con su motivo, para que la guarda nombre lo que falla en vez de sólo caer.
    """
    declarados = set(core_files_the_active_stage_declares())
    culpables = []
    for ruta in touched:
        if ruta.startswith("clinical_core/"):
            if ruta not in declarados:
                culpables.append(f"{ruta}: edita el núcleo fuera de lo que la etapa activa declara")
            continue
        for prohibido in forbidden:
            if ruta == prohibido or ruta.startswith(prohibido.rstrip("/") + "/"):
                culpables.append(f"{ruta}: {prohibido} no se toca")
                break
    return culpables


# -- El retiro del bloqueo estructural, MEDIDO y no prometido --------------------------------------------------
#: 2026-12-28 (FD-A6-01). El punto 1 del mandato exige que cada mecanismo integrado tenga un plan CONCRETO de retiro
#: de su implementación experimental. Para el bloqueo AV estructural el plan no es una promesa: es la sustitución que
#: ya se puede medir, con lo que el núcleo cubre y lo que NO cubre dicho por separado.
#:
#: Medido el 2026-12-28 sobre los cuatro casos del banco: los cuatro declaran su propio escape (38, 32, 40, 38 /min) y
#: sólo `bradycardia_avb3_78f` está en bloqueo completo. En ESE caso —el único donde el estado se aplica— la capa y el
#: núcleo dan exactamente la misma frecuencia sostenida, 32,0 /min, y ninguno usa el 38 del testigo. Por eso el retiro
#: de esta pieza no necesita decisión clínica: no cambia ninguna cifra de ningún paciente del banco.
CONDUCTION_RETIREMENT: dict = {
    "amendment": "PHASE2_AMENDMENT_6",
    "core_module": "clinical_core/conduction.py",
    "layer_module": "phase6_mechanisms/bradycardia.py",
    "what_the_core_now_covers": (
        "el deterioro de un bloqueo DECLARADO, que es 1,0 por definición y no una magnitud elegida",
        "el código de ritmo del bloqueo completo, del vocabulario que `clinical_core/state.py` ya declaraba",
        "el factor de gasto 0,50, LEÍDO de `collapse_architecture.AVB` y nunca reescrito",
        "el escape del propio paciente cuando el caso lo declara, con la referencia ya declarada como respaldo nombrado",
    ),
    "what_the_core_does_NOT_cover": (
        "la vía del potasio y la excitabilidad de membrana: sigue entera en la capa",
        "el bloqueo FARMACOLÓGICO (betabloqueo, calcioantagonista), que es un candidato de la capa y no un dato del banco",
        "el efecto del calcio sobre la conducción, que es una decisión clínica NO TOMADA",
        "la reserva cronotrópica utilizable, que vive en la Enmienda 4 y la capa compone",
    ),
    "measured_equivalence": {
        "cases_in_the_bank": 4,
        "cases_declaring_their_own_escape": 4,
        "cases_in_complete_block": 1,
        "cases_where_layer_and_core_agree_exactly": 1,
        "the_agreement": "bradycardia_avb3_78f: 32,0 /min en los dos",
        "witness_magnitude_used_by_either": None,
    },
    "retire_in_this_order": (
        "1. certificar `PHASE2_AMENDMENT_6`: mientras el registro diga CANDIDATE nada se retira",
        "2. que un adaptador registrado declare la regla `conduction_block_rule`, hoy UNSET, por decisión docente",
        "3. recién entonces `phase5_families/bradycardia.py` lee el ritmo del núcleo en vez de `mech.sustained_rate_bpm`",
        "4. y la pieza estructural sale de `phase6_mechanisms/bradycardia.py`, que conserva potasio, membrana y fármaco",
    ),
    "what_blocks_the_retirement_today": (
        "la etapa es CANDIDATE y la compuerta del linaje rechaza el núcleo activo",
        "ningún perfil del árbol declara la regla: el campo está UNSET y el núcleo no lo lee",
    ),
}


# == El itinerario de cada mecanismo, del mandato del 2026-12-29, punto 6 =========================================
# «No quiero acumular nuevas enmiendas que permanezcan indefinidamente apagadas. Cada mecanismo debe tener un
# itinerario explícito desde candidato experimental hasta integración, activación controlada, revisión de pacientes
# completos y retiro de su implementación transitoria.»
#
# Las seis etapas, en orden. Ninguna se salta y tener las anteriores no concede la siguiente, igual que la escalera
# curricular. El itinerario DECLARA dónde está cada mecanismo y qué paso concreto falta; no concede ningún paso.
ITINERARY = ("EXPERIMENTAL_CANDIDATE", "INTEGRATED_IN_THE_COMMON_CORE", "CONTROLLED_ACTIVATION",
             "COMPLETE_PATIENT_REVIEW", "TRANSITIONAL_LAYER_RETIRED", "CLINICALLY_VALIDATED")

#: Dónde está cada mecanismo hoy, MEDIDO, y cuál es el paso siguiente con su bloqueo nombrado. Una fila sin
#: `blocked_by` es una fila que miente: si nada la bloquea, el paso ya se puede dar.
MECHANISM_ITINERARY = {
    "structural_conduction_block": {
        "stage": "CONTROLLED_ACTIVATION",
        "amendment": "PHASE2_AMENDMENT_6",
        "next_step": "COMPLETE_PATIENT_REVIEW",
        "blocked_by": ("ninguna persona docente ha revisado todavía a los cuatro pacientes completos de la familia "
                       "corriendo por el núcleo: la activación es de desarrollo y en sombra, y la revisión de "
                       "pacientes completos es el paso que falta"),
        "equivalence_with_the_layer": "MEASURED_AND_EXACT_on_the_one_case_that_declares_a_block",
        "retirement_plan": "CONDUCTION_RETIREMENT, medido: retirarla no cambiaría ninguna cifra del banco",
    },
    "arrival_impairment_provenance": {
        "stage": "INTEGRATED_IN_THE_COMMON_CORE",
        "amendment": "PHASE2_AMENDMENT_7",
        "next_step": "CONTROLLED_ACTIVATION",
        "blocked_by": ("`arrival_impairment_provenance_rule` sigue UNSET y ningún caso del banco declara de qué "
                       "procedencia es su piso de llegada: qué caso declara qué procedencia es decisión docente"),
        "equivalence_with_the_layer": "NOT_APPLICABLE_no_transitional_implementation_exists",
        "retirement_plan": "no hay capa transitoria que retirar: la procedencia no existe en `phase6_mechanisms`",
    },
    "consciousness_cause_separation": {
        "stage": "INTEGRATED_IN_THE_COMMON_CORE",
        "amendment": "PHASE2_AMENDMENT_7",
        "next_step": "CONTROLLED_ACTIVATION",
        "blocked_by": ("dos de las cinco causas no tienen canal propio: el sustrato no tiene ninguno y la depresión "
                       "farmacológica comparte el canal estático de la lesión estructural. Darles canal es "
                       "estructura; DESCARGARLOS pide una constante de relajación que es decisión docente"),
        "equivalence_with_the_layer": "the layer's `independent_composition` is a candidate rule, not a mapping",
        "retirement_plan": "`phase6_mechanisms/consciousness.py` se retira cuando las cinco causas tengan canal",
    },
    "consciousness_recovery_and_relapse": {
        "stage": "EXPERIMENTAL_CANDIDATE",
        "amendment": "PHASE2_AMENDMENT_9_CONSCIOUSNESS_RECOVERY (no abierta)",
        "next_step": "INTEGRATED_IN_THE_COMMON_CORE",
        "blocked_by": ("`CAUSE_SPECIFIC` está adoptada (FD-RECOV-09) e implementada para la ÚNICA causa con "
                       "duración publicada de su corrección, la depresión farmacológica por naloxona; las otras "
                       "cuatro no tienen con qué derivarse y la capa se niega a tratarlas en vez de extrapolar",
                       "ningún caso del banco declara la procedencia de su piso de llegada, así que la partición "
                       "que esta capa consume no tiene entrada en ningún paciente real"),
        "equivalence_with_the_layer": "the candidate runs a course; nothing of it reaches the core or any screen",
        "retirement_plan": "`phase6_mechanisms/consciousness_recovery.py` se retira cuando el núcleo descargue la "
                           "carga reversible por sí mismo, leyendo la procedencia que un caso declare",
    },
}


def itinerary_problems() -> list:
    """Cada fila del itinerario está completa, en orden, y nombra su bloqueo. Una etapa fuera de la escalera, un
    paso siguiente que no es el que sigue, o un bloqueo vacío son problemas."""
    problems = []
    for name, row in MECHANISM_ITINERARY.items():
        if row["stage"] not in ITINERARY:
            problems.append(f"{name}: etapa fuera de la escalera: {row['stage']!r}")
            continue
        here = ITINERARY.index(row["stage"])
        if here + 1 >= len(ITINERARY):
            continue
        if row["next_step"] != ITINERARY[here + 1]:
            problems.append(f"{name}: el paso siguiente de {row['stage']} es {ITINERARY[here + 1]}, "
                            f"no {row['next_step']}")
        if not str(row.get("blocked_by") or "").strip():
            problems.append(f"{name}: no nombra qué lo bloquea, así que el paso ya se podría dar")
    return problems


def adapters_that_run_a_course() -> dict:
    """Qué adaptadores registrados pueden correr un curso por el núcleo. Medido llamando, no leído de una lista."""
    import runtime_shadow_families as rsf
    out = {}
    for name, adapter in sorted(rsf.REGISTERED_ADAPTERS.items()):
        case_id = list(adapter.cases)[0] if adapter.cases else None
        # *[2026-12-31, `TD-960`]* Aquí iba `adapter.anchors(case_id, witness)`, donde `witness` era **un adaptador**
        # (`adapter.witness("CENTER_REFERENCE")`) en `gi_bleed` y en `opioid`, y `None` en los otros ocho: los DIEZ se
        # medían con algo que no es un punto, y pasaba porque `anchors()` no lo leía. Lo que esta función mide es si
        # el adaptador corre un curso, no qué punto corre, así que pide el **punto comprometido**. Medido: las diez
        # respuestas son las mismas que antes.
        try:
            adapter.anchors(case_id, rsf.COMMITTED)
        except NotImplementedError:
            out[name] = False
        except Exception as error:  # una causa distinta de la que se mide: se declara en vez de contarse como falsa
            out[name] = f"OTHER:{type(error).__name__}"
        else:
            out[name] = True
    return out
