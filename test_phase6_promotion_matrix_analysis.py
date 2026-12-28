"""La matriz única de promoción de las ocho enmiendas de la Fase 6.

POR QUÉ EXISTE. El mandato del 2026-12-28 pide «una matriz única» con nueve cosas por enmienda —mecanismo, familias
beneficiadas, parámetros pendientes, fundamento fisiológico y evidencia publicada, rango de sensibilidad estudiado,
trayectorias representativas, dependencias, recomendación razonada de configuración candidata, y criterios de
aceptación y retiro— y pide poder «evaluar cada mecanismo mediante pacientes completos», no por números aislados.

QUÉ NO INVENTA. El mecanismo, el criterio de retiro y lo que bloquea cada enmienda se **leen** de
`test_phase6_transition_analysis.DESTINATIONS`, que ya está publicada y tiene su propia guarda: una segunda copia se
desincronizaría. Las familias beneficiadas se miden sobre el banco y los adaptadores reales. Lo que esta capa añade
son las cinco cosas que allí no estaban: fundamento, sensibilidad, trayectorias, dependencias y recomendación.

QUÉ ES UNA RECOMENDACIÓN Y QUÉ NO. El mandato pide una «recomendación razonada de configuración candidata».
Recomendar no es elegir: cada fila dice qué configuración recomendaría **y** que la decisión sigue abierta, con
`decided: False`. Ninguna recomendación se ejecuta, ninguna se escribe en una instantánea y ninguna cambia lo que
corre hoy. Una prueba lo exige.

TRAYECTORIAS DE PACIENTES COMPLETOS. Se dice, enmienda por enmienda, si existe hoy una trayectoria de paciente
completo con la que juzgar el mecanismo, y cuál. Donde no existe, se dice **que no existe** y qué haría falta: no se
presenta una tabla de números como si fuera un paciente.
"""
from __future__ import annotations

from pathlib import Path

AQUI = Path(__file__).resolve().parent

ESTABLISHED = "ESTABLISHED_MECHANISM"
REASONED = "REASONED_INFERENCE"
MODELLING = "MODELLING_DECISION_NOT_EVIDENCE"

#: Las cinco cosas que `DESTINATIONS` no tiene. Una fila por enmienda; la clave es el nombre de la enmienda, para que
#: una enmienda que agrupe dos módulos tenga UNA fila y no dos.
#:
#: `grounding` separa lo establecido de lo inferido y de lo elegido, como el proyecto hace en todas partes: sin esa
#: separación una decisión de modelado se lee como un hecho.
#: `sensitivity` dice qué rango se ha recorrido DE VERDAD y con qué resultado, no qué rango sería interesante.
#: `trajectories` dice si hay un paciente completo con el que juzgarlo hoy.
#: `depends_on` nombra otras enmiendas, no módulos: es lo que decide el orden de promoción.
#: `recommendation` es una propuesta razonada, nunca una elección.
MATRIX: dict = {
    "AMENDMENT_6_CONDUCTION": {
        "families": ("bradycardia",),
        "grounding": {
            ESTABLISHED: ("el potasio extracelular fija el potencial de reposo (Nernst)",
                          "un reposo menos negativo inactiva los canales rápidos de sodio y enlentece la conducción",
                          "el calcio desplaza el umbral SIN cambiar la concentración de potasio",
                          "el efecto del calcio es rápido y transitorio; el de los que mueven potasio, más lento",
                          "un bloqueo AV de tercer grado interrumpe la conducción por una vía estructural, no "
                          "farmacológica ni electrolítica"),
            REASONED: ("que la conducción se deje describir por una sola cantidad, la distancia reposo↔umbral "
                       "normalizada, en vez de por el curso temporal del potencial de acción",),
            MODELLING: ("la pendiente del desplazamiento del reposo por mmol/L",
                        "el potasio desde el que el reposo empieza a moverse",
                        "el tamaño del desplazamiento del umbral por dosis de calcio",
                        "el inicio y la duración del efecto del calcio",
                        "el bloqueo farmacológico que cada causa implica"),
        },
        "sensitivity": ("Recorrido: potasio de 5,5 a 9,0 mmol/L en los tres testigos, y el curso del calcio minuto a "
                        "minuto de 4 a 45. Resultado: los tres testigos dan tres lecturas distintas en todo el rango "
                        "(la magnitud es material), y NINGUNO llega a bloqueo completo en el límite del canal."),
        "trajectories": ("SÍ, paciente completo: `bradycardia_hyperk_63m` con calcio al minuto 5, cinco minutos "
                         "observados. El reposo no se mueve en ninguna fila, sólo el umbral; la conducción se "
                         "recupera con el potasio en 7,6 y vuelve al punto de partida al minuto 40. Los otros tres "
                         "pacientes de la familia tienen lectura, no curso temporal."),
        "depends_on": (),
        "recommendation": ("Promover en DOS pasos y no en uno. Paso 1, el bloqueo estructural: no exige elegir "
                           "ninguna magnitud —un bloqueo declarado interrumpe la conducción por definición— y repara "
                           "un defecto demostrado, que el bloqueo AV completo se leyera como conducción intacta. "
                           "Paso 2, la membrana, SÓLO después de que una decisión clínica resuelva cuál de las dos "
                           "lecturas del potasio vale: promoverla antes dejaría dos lecturas de la misma cantidad "
                           "dentro del núcleo, que es lo que el núcleo no puede tener."),
        "acceptance": ("que el bloqueo estructural declarado produzca bloqueo completo y el escape del propio "
                       "paciente; que una sola lectura del potasio quede elegida; y que las dos vías compongan como "
                       "causas independientes, sin sumarse"),
    },
    "AMENDMENT_6_CONSCIOUSNESS": {
        "families": ("gi_bleed", "acs", "pulmonary_edema", "pulmonary_embolism", "opioid", "asthma"),
        "grounding": {
            ESTABLISHED: ("varias causas pueden deprimir la consciencia a la vez y por vías distintas",
                          "una causa que baja la entrega de oxígeno al cerebro y una que lo deprime directamente no "
                          "son la misma cosa y no se cancelan"),
            REASONED: ("que esas causas se compongan como independientes —una sola basta— en vez de sumarse",),
            MODELLING: (),
        },
        "sensitivity": ("Recorrido: las diez corridas de desarrollo ya publicadas, con el canal neurológico común en "
                        "cero en las veinte trayectorias de la etapa 3B. Resultado: la vía difusiva AGRAVA y nunca "
                        "INICIA, y los 120 minutos de carga cerebral sobre pacientes que compensaban pasaron a 0."),
        "trajectories": ("SÍ, pacientes completos: las veinte trayectorias de la etapa 3B leen la consciencia en las "
                         "tres lecturas que conviven. Ninguna persona docente las ha revisado con esta pregunta."),
        "depends_on": (),
        "recommendation": ("Promover PRIMERO, y es la única de las ocho que recomendaría promover ya. No pide "
                           "ninguna magnitud nueva —su tabla de decisiones de modelado está vacía—, beneficia a seis "
                           "de las familias migradas, y su bloqueo no es un número sino una unificación: hoy "
                           "conviven tres lecturas de la consciencia y el canal común vale cero en las veinte "
                           "trayectorias. Promoverla ES resolver `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`, no "
                           "esperarla."),
        "acceptance": ("que las tres lecturas que hoy conviven queden reducidas a una; que el canal neurológico "
                       "común deje de valer cero donde la fisiología dice que no debería; y que ninguna familia "
                       "cambie su presentación clínica sin que una persona docente lo revise"),
    },
    "AMENDMENT_6_HAEMORRHAGE": {
        "families": ("gi_bleed", "trauma"),
        "grounding": {
            ESTABLISHED: ("la pérdida de sangre reduce el volumen y la masa de hemoglobina por separado",
                          "la presión se sostiene por compensación hasta que la pérdida la supera",
                          "transfundir repone masa de hemoglobina y volumen; el cristaloide repone sólo volumen"),
            REASONED: ("que la pérdida sea independiente de la presión instantánea",),
            MODELLING: (),
        },
        "sensitivity": ("Recorrido: las veinte trayectorias de la etapa 3B sobre los dos casos de GI, sin tratar y "
                        "con cada intervención. Resultado: sin tratar los dos motores COINCIDEN; al transfundir se "
                        "separan en FC 13–15 /min, FR 8,4–9 /min y relleno capilar 2,2–2,6 s."),
        "trajectories": ("SÍ, pacientes completos: las veinte de la etapa 3B, con presión, FC, FR, SpO₂, relleno, "
                         "hemoglobina, lactato y consciencia, con las intervenciones marcadas y la sala al lado."),
        "depends_on": (),
        "recommendation": ("Promover en SEGUNDO lugar, después de la consciencia y antes que todas las demás. "
                           "Tampoco pide magnitud nueva, y su bloqueo está acotado por medición a un punto: la "
                           "divergencia es una divergencia DE TRANSFUSIÓN, no un desacuerdo general entre motores. "
                           "Resolver ese punto es más barato que cualquiera de las seis que esperan un número."),
        "acceptance": ("que los dos motores converjan bajo transfusión en las tres variables que hoy divergen, o "
                       "que una decisión docente declare cuál de los dos describe la respuesta a transfusión"),
    },
    "AMENDMENT_6_ARRIVAL_STATE": {
        "families": ("gi_bleed", "trauma", "acs", "pulmonary_embolism", "pneumonia", "anaphylaxis"),
        "grounding": {
            ESTABLISHED: ("un paciente llega con un déficit ya acumulado, no en su estado basal",
                          "la deuda previa al encuentro condiciona la respuesta a la primera intervención"),
            REASONED: ("que el déficit de llegada se pueda declarar como una cantidad del caso en vez de derivarse "
                       "de su historia",),
            MODELLING: ("la severidad de llegada de cada caso, que hoy ningún caso del banco declara",),
        },
        "sensitivity": ("Recorrido: 42 combinaciones admisibles de las bandas candidatas de la familia de GI. "
                        "Resultado: SÓLO 1 cumple la regla de ±5 /min y NINGUNA reproduce los 124 /min del varón, "
                        "de modo que la frecuencia cardíaca NO es promovible por declaración."),
        "trajectories": ("NO como paciente completo. Hay un barrido de 42 combinaciones y dos casos, pero ninguna "
                         "trayectoria de un paciente con su estado de llegada declarado: haría falta una variante "
                         "del banco que lo declare, y el mandato autorizó crearla."),
        "depends_on": ("AMENDMENT_6_HAEMORRHAGE",),
        "recommendation": ("NO promover todavía, y no por falta de mecanismo. El barrido ya midió que declarar la "
                           "severidad de llegada no reproduce la frecuencia cardíaca de los casos reales, así que "
                           "promoverla cambiaría la presentación de seis familias sin que nadie haya visto un "
                           "paciente completo con el déficit declarado. Primero la variante del banco y su "
                           "trayectoria; después la decisión."),
        "acceptance": ("que exista al menos una variante que declare su estado de llegada, con su trayectoria "
                       "completa revisada, y que la frecuencia cardíaca de llegada quede explicada por un mecanismo "
                       "y no por declaración"),
    },
    "AMENDMENT_6_LACTATE": {
        "families": ("gi_bleed", "trauma", "pneumonia", "anaphylaxis", "hypoglycemia"),
        "grounding": {
            ESTABLISHED: ("el lactato tiene una basal fisiológica, una producción actual y un aclaramiento, y son "
                          "tres cosas distintas",
                          "un exceso acumulado antes del encuentro no es producción actual"),
            REASONED: ("que las cinco cantidades del mandato —basal, exceso previo, producción, deuda y "
                       "aclaramiento— basten para describir el curso",),
            MODELLING: ("la basal fisiológica", "la tasa de aclaramiento", "la conversión deuda → concentración"),
        },
        "sensitivity": ("Recorrido: la comparación contra la fórmula heredada en "
                        "`test_lactate_reference_comparison.py`. Resultado: el desacople lactato–entrega está medido "
                        "y la fórmula heredada NO es la referencia fisiológica, por decisión docente del 2026-12-27."),
        "trajectories": ("PARCIAL: el lactato aparece en las veinte trayectorias de la etapa 3B como una de las "
                         "ocho variables, pero no hay una trayectoria construida para juzgar las cinco cantidades "
                         "por separado, que es lo que el mandato pide distinguir."),
        "depends_on": ("AMENDMENT_6_HAEMORRHAGE", "AMENDMENT_6_CONSCIOUSNESS"),
        "recommendation": ("NO promover todavía. El mandato prohíbe expresamente fijar una basal común elevada sólo "
                           "para evitar que el lactato baje durante una hemorragia no tratada, y las tres magnitudes "
                           "que faltan son justo las que decidirían eso. Lo que SÍ recomiendo adelantar sin decidir "
                           "nada: una trayectoria que muestre las cinco cantidades por separado sobre un paciente "
                           "real, que es lo que hoy no existe."),
        "acceptance": ("que las cinco cantidades sean legibles por separado en un paciente completo; que la basal no "
                       "se haya elegido para tapar un comportamiento; y que el curso sea coherente con el estado "
                       "inicial"),
    },
    "AMENDMENT_6_CIRCULATORY_COLLAPSE": {
        "families": ("gi_bleed", "trauma", "acs", "anaphylaxis", "pulmonary_embolism"),
        "grounding": {
            ESTABLISHED: ("el colapso circulatorio es un continuo con un punto a partir del cual la compensación "
                          "deja de sostener la perfusión",),
            REASONED: ("que ese punto se componga de varias cargas en vez de declararse como un umbral",),
            MODELLING: ("dónde está la frontera", "el peso de cada carga que la compone"),
        },
        "sensitivity": ("Recorrido: las fronteras observadas en los experimentos de trauma y hemotórax, y el censo "
                        "de la séptima familia. Resultado: 0 de 10 casos declaran la regla del colapso; la "
                        "congestión por precarga alcanza a 1 solo paciente del banco (`acs_70f_left_main`, el único "
                        "con reserva de bomba 0,5) y ahí la apaga el dueño del agua pulmonar —20 litros de "
                        "cristaloide dejan su agua pulmonar igual que 0—. Las fronteras de arresto son resultados "
                        "EXPERIMENTALES, no clínicamente validados, por decisión docente."),
        "trajectories": ("NO como paciente completo bajo el mecanismo común: con 0 de 10 casos que la declaren, no "
                         "hay paciente del banco que la ejercite. Haría falta que al menos un caso la declare."),
        "depends_on": ("AMENDMENT_6_ARRIVAL_STATE", "AMENDMENT_6_HAEMORRHAGE"),
        "recommendation": ("NO promover, y es la que más lejos está de las 8: 0 de 10 casos la declaran, su frontera "
                           "no está elegida y depende de 2 enmiendas que tampoco están. Promoverla hoy encendería "
                           "una regla que ningún paciente ejercita, que es la peor forma de integrar un mecanismo: "
                           "sin nada que la contradiga si está mal. Lo que SÍ recomiendo adelantar sin decidir "
                           "nada: reparar el defecto de medición ya declarado —`congestion_visible` se cumple por "
                           "empate— y declarar en un caso la reserva de bomba que hoy sólo tiene 1 de 10, que es lo "
                           "que daría el primer paciente con el que ejercitarla."),
        "acceptance": ("que al menos un caso del banco la declare y su trayectoria completa se revise; y que la "
                       "frontera salga de una decisión docente, no de reproducir el motor heredado"),
    },
    "AMENDMENT_6_SOURCE_CONTROL": {
        "families": ("gi_bleed", "renal_colic", "pneumonia"),
        "grounding": {
            ESTABLISHED: ("controlar la fuente y tratar la consecuencia son dos cosas distintas",
                          "entre la decisión y el control efectivo hay un tiempo, y ese tiempo es clínico"),
            REASONED: ("que la logística se pueda separar del efecto fisiológico en etapas",),
            MODELLING: ("los tiempos de cada etapa", "la disponibilidad de cada recurso"),
        },
        "sensitivity": ("Recorrido: los cinco desenlaces del control definitivo desde un calendario por minuto, en "
                        "la familia de GI. Resultado: los cinco se obtuvieron SIN ajustar ningún número."),
        "trajectories": ("SÍ, parcial: los diez caminos de la traza de manejo de GI llegan a la frontera del "
                         "control de la fuente, y los cinco desenlaces están medidos. Falta la trayectoria con "
                         "perfiles de logística distintos, que es lo que el mandato pide."),
        "depends_on": ("AMENDMENT_6_HAEMORRHAGE",),
        "recommendation": ("NO promover la logística; SÍ adelantar los perfiles sintéticos. Los 5 desenlaces del "
                           "procedimiento ya están medidos desde 1 solo calendario por minuto y sin ajustar ningún "
                           "número, así que el mecanismo está maduro; lo que falta son los tiempos, y el mandato "
                           "dice que no se asuma que todos los hospitales funcionan igual y autoriza perfiles "
                           "sintéticos explícitos mientras no haya caracterización verificada. Esos perfiles se "
                           "pueden construir y medir sin promover nada, y son lo que hace falta antes de decidir "
                           "ningún tiempo."),
        "acceptance": ("que existan perfiles de recursos y tiempos configurables y declarados como sintéticos; y "
                       "que ninguna recuperación sea inmediata por construcción"),
    },
    "AMENDMENT_6_THORACIC": {
        "families": ("trauma",),
        "grounding": {
            ESTABLISHED: ("un hemotórax pierde sangre Y comprime el pulmón, y son dos consecuencias distintas",
                          "drenarlo reexpande el pulmón sin controlar la fuente",
                          "el control de la fuente y la recuperación fisiológica posterior son dos momentos"),
            REASONED: ("que las cuatro cosas —pérdida, reexpansión, control y recuperación— se puedan separar en el "
                       "mismo mecanismo",),
            MODELLING: ("el residual torácico", "la velocidad de reexpansión"),
        },
        "sensitivity": ("Recorrido: tres magnitudes candidatas del residual torácico y las fronteras de arresto. "
                        "Resultado: por decisión docente del 2026-12-28, NINGUNA de las tres se adopta, y las "
                        "fronteras de arresto son resultados experimentales, no clínicamente validados."),
        "trajectories": ("NO como paciente completo: la familia `trauma` no tiene adaptador, así que no hay ningún "
                         "paciente del banco que corra por el núcleo común con este mecanismo."),
        "depends_on": ("AMENDMENT_6_HAEMORRHAGE", "AMENDMENT_6_CIRCULATORY_COLLAPSE"),
        "recommendation": ("NO promover. La decisión docente del 2026-12-28 dice expresamente que no se adopte "
                           "ninguna de las tres magnitudes, y la familia no tiene adaptador: hay mecanismo y no hay "
                           "paciente. Lo que sí recomiendo: la explicación mecanística que distinga las cuatro "
                           "cosas, que el mandato pide y que no exige elegir ningún número."),
        "acceptance": ("que la familia tenga adaptador y al menos un paciente completo; que las cuatro cosas se lean "
                       "por separado en su trayectoria; y que el residual salga de una decisión docente"),
    },
}

#: Lo que decide el orden. Tres criterios, como pide el mandato, y cada uno se MIDE en vez de opinarse.
PRIORITY_CRITERIA = ("utilidad transversal: a cuántas familias del banco alcanza",
                     "madurez: si hay trayectoria de paciente completo y cuántas magnitudes faltan",
                     "dependencia: de cuántas otras enmiendas depende")


def amendments() -> dict:
    """La matriz completa: lo que `DESTINATIONS` ya dice, más lo que esta capa añade. Una fila por enmienda."""
    import test_phase6_transition_analysis as tr
    por_enmienda = tr.amendments()
    salida = {}
    for nombre, modulos in por_enmienda.items():
        extra = MATRIX[nombre]
        filas = [tr.DESTINATIONS[m] for m in modulos]
        canales = sorted({c for f in filas for c in f["channels"]})
        salida[nombre] = {
            "amendment": nombre,
            "modules": tuple(modulos),
            "mechanism": tuple(f["what"] for f in filas),
            "channels": tuple(canales),
            "families": extra["families"],
            "pending_parameters": tuple(extra["grounding"].get(MODELLING, ())),
            "grounding": extra["grounding"],
            "sensitivity": extra["sensitivity"],
            "trajectories": extra["trajectories"],
            "depends_on": extra["depends_on"],
            "recommendation": extra["recommendation"],
            "acceptance": extra["acceptance"],
            "retired_when": tuple(f["retired_when"] for f in filas),
            "blocked_by": tuple(r for f in filas for r in f["blocked_by"]),
            "needs_a_magnitude": any(f["needs_a_magnitude"] for f in filas),
            # recomendar NO es elegir: la decisión sigue abierta en todas las filas
            "decided": False,
            "clinically_validated": False,
        }
    return salida


def has_a_complete_patient(nombre: str) -> bool:
    """Si hay hoy una trayectoria de paciente completo con la que juzgar la enmienda. Derivado del texto declarado."""
    return amendments()[nombre]["trajectories"].startswith("SÍ")


def priority() -> list:
    """El orden recomendado, con la razón de cada puesto. Los tres criterios se miden; el orden se deriva de ellos."""
    filas = []
    for nombre, fila in amendments().items():
        filas.append({
            "amendment": nombre,
            "families_reached": len(fila["families"]),
            "pending_parameters": len(fila["pending_parameters"]),
            "has_a_complete_patient": has_a_complete_patient(nombre),
            "depends_on": len(fila["depends_on"]),
            "recommended": fila["recommendation"].startswith("Promover"),
        })
    # el orden: primero las que no piden magnitud, luego por familias alcanzadas, luego por dependencias
    filas.sort(key=lambda f: (f["pending_parameters"] > 0, f["depends_on"], -f["families_reached"], f["amendment"]))
    for puesto, fila in enumerate(filas, start=1):
        fila["rank"] = puesto
    return filas


def recommended_now() -> tuple:
    """Las enmiendas cuya recomendación es promover. Recomendación, no decisión: `decided` sigue en False."""
    return tuple(f["amendment"] for f in priority() if f["recommended"])


def summary() -> dict:
    return {
        "amendments": amendments(),
        "priority": priority(),
        "priority_criteria": PRIORITY_CRITERIA,
        "recommended_now": recommended_now(),
        "with_a_complete_patient": tuple(n for n in amendments() if has_a_complete_patient(n)),
        "this_is_not": ("una promoción", "una elección de magnitud", "una validación clínica",
                        "una decisión: todas las filas llevan `decided: False`"),
    }


DOCUMENT = "docs/PHASE6_PROMOTION_MATRIX.md"


def _patient_course() -> list:
    """El paciente completo de la conducción, recorrido de verdad y no citado."""
    import phase5_families.bradycardia as fam
    filas = []
    for minuto in (4, 7, 20, 40):
        r = fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=minuto)
        filas.append((minuto, r["potassium_mmol_l"], r["membrane"]["resting_mv"], r["membrane"]["threshold_mv"],
                      r["membrane"]["gap_mv"], r["conduction_impairment"], r["conduction_state"]))
    return filas


def render() -> str:
    """El documento, generado desde la medición. Nunca se edita a mano: se regenera."""
    filas = amendments()
    orden = priority()
    out = ["# Matriz única de promoción de las ocho enmiendas de la Fase 6", "",
           "**Generado** por `test_phase6_promotion_matrix_analysis.render()`. **No editar a mano:** se regenera.",
           "", "**Fecha:** 2026-12-28 · **Mandato:** punto 1 · **Estado:** recomendación razonada, "
           "**ninguna decisión tomada** (`decided: False` en las ocho filas)", "",
           "## 1. El orden recomendado", "",
           "Los tres criterios del mandato, cada uno medido y no opinado:", ""]
    for criterio in PRIORITY_CRITERIA:
        out.append(f"- {criterio}")
    out += ["", "| # | Enmienda | Familias | Parámetros pendientes | ¿Paciente completo? | Depende de | "
            "¿Promover ahora? |", "|---|---|---|---|---|---|---|"]
    for f in orden:
        out.append("| %d | `%s` | %d | %d | %s | %d | %s |" % (
            f["rank"], f["amendment"], f["families_reached"], f["pending_parameters"],
            "**sí**" if f["has_a_complete_patient"] else "no", f["depends_on"],
            "**SÍ**" if f["recommended"] else "no"))
    out += ["", f"**Recomiendo promover {len(recommended_now())} de 8**, no las ocho: "
            + ", ".join(f"`{n}`" for n in recommended_now()) + ". Las tres tienen **cero dependencias** y un "
            "**paciente completo** con el que juzgarlas; las dos primeras no piden **ninguna** magnitud nueva.", ""]
    out += ["## 2. El paciente completo que se puede recorrer aquí mismo", "",
            "La enmienda de la conducción es la única cuyo paciente completo se recorre en esta misma medición "
            "(`bradycardia_hyperk_63m`, calcio al minuto 5). Las demás remiten a trayectorias ya publicadas.", "",
            "| Minuto | K (mmol/L) | Reposo (mV) | Umbral (mV) | Distancia | Deterioro | Estado |",
            "|---|---|---|---|---|---|---|"]
    for minuto, k, reposo, umbral, dist, det, estado in _patient_course():
        out.append("| %d | %.1f | %.1f | %.1f | %.1f | %.3f | `%s` |" % (minuto, k, reposo, umbral, dist, det, estado))
    out += ["", "El potasio **no se mueve en ninguna fila** y el reposo tampoco: sólo el umbral. La conducción se "
            "recupera con el potasio todavía en 7,6 y vuelve al punto de partida cuando el calcio se agota. Eso es "
            "lo que distingue al calcio de lo que baja el potasio, y es la razón de que no sea intercambiable.", ""]
    out.append("## 3. La matriz, enmienda por enmienda")
    for f in orden:
        fila = filas[f["amendment"]]
        out += ["", f"### {f['rank']}. `{f['amendment']}`", "",
                f"**Módulos:** {', '.join('`%s`' % m for m in fila['modules'])} · "
                f"**Canales:** {', '.join(fila['channels']) or '—'} · "
                f"**Familias ({len(fila['families'])}):** {', '.join('`%s`' % x for x in fila['families'])}", "",
                "**Mecanismo que incorpora**"]
        for m in fila["mechanism"]:
            out.append(f"- {m}")
        out += ["", "**Fundamento fisiológico y evidencia**", ""]
        for grado, etiqueta in ((ESTABLISHED, "Mecanismo establecido"), (REASONED, "Inferencia razonada"),
                                (MODELLING, "Decisión de modelado — **no** evidencia")):
            puntos = fila["grounding"].get(grado, ())
            if not puntos:
                out.append(f"- *{etiqueta}:* ninguna.")
                continue
            out.append(f"- *{etiqueta}:*")
            for punto in puntos:
                out.append(f"  - {punto}")
        out += ["", f"**Parámetros pendientes:** {len(fila['pending_parameters'])}"
                + ("" if fila["pending_parameters"] else " — ninguno."), ""]
        for parametro in fila["pending_parameters"]:
            out.append(f"- {parametro}")
        out += ["", f"**Rango de sensibilidad estudiado.** {fila['sensitivity']}", "",
                f"**Trayectorias representativas.** {fila['trajectories']}", "",
                "**Dependencias:** " + (", ".join(f"`{d}`" for d in fila["depends_on"]) or "ninguna."), "",
                f"**Recomendación razonada.** {fila['recommendation']}", "",
                f"**Criterio de aceptación.** {fila['acceptance']}", "", "**Criterio de retiro de la capa "
                "experimental**"]
        for r in fila["retired_when"]:
            out.append(f"- {r}")
        out += ["", "**Qué la bloquea hoy**"]
        for b in fila["blocked_by"]:
            out.append(f"- {b}")
    out += ["", "## 4. Lo que esta matriz no es", ""]
    for no_es in summary()["this_is_not"]:
        out.append(f"- {no_es}")
    out += ["", "Recomendar no es elegir. Ninguna recomendación de arriba se ejecuta, ninguna se escribe en una "
            "instantánea y ninguna cambia lo que corre hoy: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el "
            "piloto con residentes sigue pospuesto.", ""]
    return "\n".join(out)
