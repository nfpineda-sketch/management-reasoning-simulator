"""La reconciliación del registro único contra las decisiones posteriores. Capa de proceso, **sólo lectura**.

Apartado 9 del mandato del 2026-12-29: «Revisa el registro único completo contra las decisiones posteriores.
Identifica dependencias entre decisiones y evita pedir nuevamente autorizaciones ya otorgadas. Clasifica cada
entrada como: resuelta explícitamente · autorizada para implementación · autorizada para integración experimental ·
superada por evidencia posterior · pendiente de validación clínica · pendiente de validación educativa · diferida
por decisión institucional.»

QUÉ HACE ESTA CAPA, Y QUÉ NO HACE
----------------------------------
Hace tres cosas y ninguna más:

1. **Lee** `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` y saca de él su inventario de entradas, sin que nadie lo
   escriba a mano: los identificadores propios (`C-D0`, `TR-4`, `GI-D5`, …) y las secciones con seis campos que no
   llevan identificador. Si el registro gana una entrada y esta capa no la clasifica, **falla cerrado**.
2. **Declara** la clase de cada entrada, con su porqué, sus dependencias y la fuente que la mueve.
3. **Rinde** el documento. Nada se borra del registro: una entrada que cambia de clase sigue en su sitio, y esta
   capa dice en qué clase queda, no la reemplaza. El registro es la fuente; esto es su lectura.

LAS TRES REGLAS QUE EL MANDATO FIJA, HECHAS CÓDIGO
---------------------------------------------------
* «Una decisión experimental **no equivale** a una aprobación clínica»: `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL`
  y `PENDIENTE_DE_VALIDACION_CLINICA` son clases distintas y una entrada no puede llevar las dos; y ninguna entrada
  experimental declara magnitud aprobada. Lo comprueba una prueba, no este comentario.
* «Una decisión diferida **no debe eliminarse del registro** ni detener líneas independientes»: toda entrada
  diferida conserva su fila y declara qué sigue siendo posible sin ella (`sin_resolverla`).
* «Evita pedir nuevamente autorizaciones ya otorgadas»: `ya_autorizado` marca las entradas cuya autorización está
  concedida, con la fuente que la concede. Son las que **no** se vuelven a plantear.

LA CONTRADICCIÓN NO SE RESUELVE
--------------------------------
`CLAUDE.md` manda señalar una contradicción entre fuentes y pedir decisión, sin elegir en silencio ni crear una
tercera versión. `TD-660` y `TD-680` hallaron el **mismo** defecto el mismo día y lo leen al revés. Esta capa no
elige: declara la entrada con **las dos clases candidatas** y ninguna escogida, y una prueba comprueba que es la
única entrada así y que sigue sin resolver.

LO QUE NO ES. No es una decisión, no concede nada, no toca fisiología, autoridad, el lector, `clinical_core/`,
`validation/`, los baselines ni ningún registro sellado, no persiste nada, no usa IA y no puntúa nada. Clasificar
una entrada como «autorizada» no la ejecuta: dice dónde está su autorización.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs" / "REGISTRO_UNICO_DECISIONES_PENDIENTES.md"
DEUDA = RAIZ / "docs" / "REGISTRO_DEUDA_TECNICA.md"

VERSION = "DR-1"

# == las siete clases, con las palabras del mandato ================================================================
RESUELTA = "RESUELTA_EXPLICITAMENTE"
IMPLEMENTACION = "AUTORIZADA_PARA_IMPLEMENTACION"
EXPERIMENTAL = "AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL"
SUPERADA = "SUPERADA_POR_EVIDENCIA_POSTERIOR"
CLINICA = "PENDIENTE_DE_VALIDACION_CLINICA"
EDUCATIVA = "PENDIENTE_DE_VALIDACION_EDUCATIVA"
DIFERIDA = "DIFERIDA_POR_DECISION_INSTITUCIONAL"

CLASES = (RESUELTA, IMPLEMENTACION, EXPERIMENTAL, SUPERADA, CLINICA, EDUCATIVA, DIFERIDA)

#: Qué dice cada clase, y —lo que importa— qué NO se sigue de ella.
SIGNIFICADO: dict = {
    RESUELTA: {
        "frase": "resuelta explícitamente",
        "dice": "una decisión nombrada la resolvió, y el registro conserva la fila con su nueva clase.",
        "no_dice": ("Que esté implementada, certificada o validada clínicamente. Resolver una dirección no "
                     "aprueba ninguna magnitud."),
    },
    IMPLEMENTACION: {
        "frase": "autorizada para implementación",
        "dice": "el trabajo está autorizado y no requiere volver a preguntar; lo que falta es hacerlo.",
        "no_dice": ("Que su resultado esté aprobado, ni que activarlo esté concedido. La autorización es del "
                     "trabajo, no de su efecto sobre lo que el residente ve."),
    },
    EXPERIMENTAL: {
        "frase": "autorizada para integración experimental",
        "dice": ("puede construirse, encenderse en desarrollo y medirse, con sus magnitudes marcadas como "
                  "candidatas."),
        "no_dice": ("UNA DECISIÓN EXPERIMENTAL NO EQUIVALE A UNA APROBACIÓN CLÍNICA. No valida ninguna "
                     "magnitud, no amplía ninguna autoridad y no llega a ningún residente."),
    },
    SUPERADA: {
        "frase": "superada por evidencia posterior",
        "dice": "una medición o una decisión posterior cambió su premisa o la repartió en otras entradas.",
        "no_dice": ("Que la pregunta haya desaparecido: la fila sigue, y dice qué entrada la sustituye."),
    },
    CLINICA: {
        "frase": "pendiente de validación clínica",
        "dice": "exige elegir una magnitud fisiológica, un ancla clínica o un juicio clínico que nadie ha dado.",
        "no_dice": ("Que el desarrollo esté detenido: cada fila declara qué sigue siendo posible sin ella."),
    },
    EDUCATIVA: {
        "frase": "pendiente de validación educativa",
        "dice": "exige una decisión docente sobre metodología, currículo o lo que el residente ve.",
        "no_dice": ("Que la infraestructura falte: en casi todas está hecha, probada y apagada."),
    },
    DIFERIDA: {
        "frase": "diferida por decisión institucional",
        "dice": "se posterga por indicación expresa, y NO SE ELIMINA DEL REGISTRO.",
        "no_dice": ("Que detenga ninguna línea independiente. Diferida es diferida, no cancelada."),
    },
}

# == las fuentes que mueven una entrada ============================================================================
#: El mandato de hoy, por apartado. Una entrada que cambia de clase dice por cuál.
MANDATO = "mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico)"
M_PRIORIDAD = f"{MANDATO}, apartado 1 (prioridad estratégica)"
M_TR = f"{MANDATO}, apartado 2 (resolución de TR-1 a TR-5)"
M_D = f"{MANDATO}, apartado 3 (resolución de D0 a D8)"
M_CURRICULO = f"{MANDATO}, apartado 8 (currículo y Management Trace)"
M_REGISTRO = f"{MANDATO}, apartado 9 (reconciliación del registro único)"
M_CERT = f"{MANDATO}, apartado 10 (certificaciones y autonomía)"
DIRECCIONES = "las cinco direcciones clinicas del 2026-12-30 (C-D19 a C-D23)"
FILTRO = "apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro)"

#: Las entradas que el encargo de hoy nombra como resueltas. Se declaran aquí, en un solo sitio, para que una
#: prueba pueda comprobar que **todas** cambiaron de clase y ninguna se quedó fuera.
RESUELTAS_HOY = ("TR-1", "TR-2", "TR-3", "TR-4", "TR-5",
                 "C-D0", "C-D1", "C-D2", "C-D3", "C-D4", "C-D5", "C-D6", "C-D7", "C-D8",
                 "C-D12", "C-D13", "C-D14")

#: Tres de las nombradas **no** quedan en `RESUELTA_EXPLICITAMENTE`, y conviene que la razón esté declarada y no
#: se deduzca de la tabla: dos las había repartido ya un ciclo anterior y la tercera autoriza implementar sin
#: autorizar activar. Una prueba comprueba que el conjunto de excepciones es exactamente éste.
RESUELTAS_HOY_EN_OTRA_CLASE: dict = {
    "TR-1": ("el ciclo del 2026-12-29 midió que su premisa era parcialmente falsa y la repartió dentro de TR-5, "
             "que es la que el mandato aprueba: resolverla es resolver TR-5."),
    "TR-2": ("su plomería quedó construida y medida, y la pregunta clínica que quedaba se trasladó a TR-4, que es "
             "la que el mandato aprueba."),
    "TR-3": ("el mandato autoriza «toda la implementación necesaria» y dice expresamente que la **activación** "
             "sigue condicionada a sus cuatro requisitos técnicos y cuatro docentes: autorizar implementar no es "
             "resolver la concesión."),
}

#: De esas, aquellas cuyo texto literal NO está en el contexto de esta reconciliación: el apartado 3 del mandato
#: llegó recortado y las resoluciones de D5 a D8 no se leyeron palabra por palabra. Se clasifican por la
#: instrucción del encargo, y se MARCAN, porque citar un literal que no se leyó sería inventarlo.
LITERAL_NO_LEIDO = ("C-D5", "C-D6", "C-D7", "C-D8", "C-D12", "C-D13", "C-D14")

#: Las dieciséis entradas cuya autorización ya estaba dada antes de hoy y que, por el propio mandato, NO se vuelven
#: a plantear. La lista es la que esta reconciliación produce; la prueba la recalcula desde `CLASIFICACION`.
AUTORIZACION_PREVIA = FILTRO

#: Las parejas que el propio registro declara como «se deciden juntas»: cada una es una dependencia en los dos
#: sentidos, y por eso aparecerían como un ciclo si no se dijera que lo son. No son un defecto del grafo: son la
#: forma de la decisión, y una prueba comprueba que no hay ninguna otra pareja recíproca.
PAREJAS_CONJUNTAS: dict = {
    ("GI-D1", "GI-D2"): ("la hemoglobina de llegada y la ganancia por unidad salen de la misma constante de "
                          "relleno de plasma: «una decisión sobre una fija la otra», y las dos van al grupo A del "
                          "paquete docente en la misma sesión."),
    ("C-D2", "GI-D3"): ("la frecuencia respiratoria y las ganancias ácido-base son los dos lados de lo mismo: el "
                         "apartado 3 ordena desarrollar la respiración DESDE la fisiología ácido-base, de modo "
                         "que la fracción de la taquipnea y el movimiento del gas se deciden a la vez."),
    ("C-D4", "C-L1"): ("`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` es una de las tres limitaciones de `C-L1` y a la vez "
                        "el requisito de la segunda mitad de `C-D4`: la fila lo dice, «es la misma pregunta»."),
    ("E-C3", "U-3"): ("son la misma verificación de fuentes vista desde el paquete docente y desde el ciclo "
                       "curricular: `V1` es la decisión y `V2`-`V5` el trabajo con el PDF delante."),
    ("dos_clasificadores_hueco", "encuadre_r1_06"): ("es la misma pregunta de `TD-531` escrita dos veces en el "
                                                      "registro: qué clasificación de los dos comportamientos de "
                                                      "`R1-06` es la correcta."),
}


# == la contradicción que no se resuelve ===========================================================================
CONTRADICCION = "TD-660 / TD-680"
#: Las dos lecturas, cada una con la clase a la que llevaría. Ninguna escogida.
CONTRADICCION_LECTURAS: dict = {
    "TD-660": {"lee": "un literal equivocado: `profile(\"committed\")` por `COMMITTED == \"committed_default\"`",
               "recomienda": "sustituirlo por la constante; «no es una decisión, es un literal equivocado»",
               "clase_candidata": IMPLEMENTACION},
    "TD-680": {"lee": "una cifra publicada: esos arneses midieron el rincón superior y se revisaron así",
               "recomienda": "dejar `profile(\"upper\")` explícito, que no mueve ninguna cifra, y decidirlo",
               "clase_candidata": EDUCATIVA},
}


# == el inventario, leído del registro y no escrito a mano =========================================================
_ID_ENCABEZADO = re.compile(r"^#{3,4}\s+`?([A-Z]{1,3}-[A-Z]?[A-Z0-9]{0,3}\d+[a-z]?)`?\s*(?:·|—|-)")
_ID_FILA = re.compile(r"^\|\s*`([A-Z]{1,3}-[A-Z]?\d+[a-z]?)`\s*·")
#: Lo que marca que una sección SIN identificador es una entrada y no un contenedor: lleva los campos de decisión.
_CAMPOS = re.compile(r"\*\*Qué se decide|\*\*Qué se pide|\*\*Quién decide|^\|\s*campo\s*\|\s*contenido\s*\|")


def inventario(texto: str | None = None) -> dict:
    """Las entradas que el registro tiene hoy: las de identificador propio y las secciones de seis campos.

    Una sección `##` que contiene entradas identificadas es un **contenedor** y no cuenta como entrada; una que no
    contiene ninguna pero lleva los campos de decisión **sí** cuenta. La regla se decide sobre el texto, no sobre
    una lista, porque una lista escrita a mano es lo que se queda atrás cuando el registro crece.
    """
    lineas = (REGISTRO.read_text(encoding="utf-8") if texto is None else texto).splitlines()
    identificados: list = []
    secciones: list = []
    actual: dict | None = None
    for numero, linea in enumerate(lineas, start=1):
        limpia = linea.strip()
        if linea.startswith("## "):
            actual = {"titulo": linea[3:].strip(), "linea": numero, "ids": 0, "campos": 0}
            secciones.append(actual)
            continue
        encontrado = _ID_ENCABEZADO.match(limpia) or _ID_FILA.match(limpia)
        if encontrado:
            if encontrado.group(1) not in [item["clave"] for item in identificados]:
                identificados.append({"clave": encontrado.group(1), "linea": numero,
                                      "seccion": None if actual is None else actual["titulo"]})
            if actual is not None:
                actual["ids"] += 1
        if actual is not None and _CAMPOS.search(limpia):
            actual["campos"] += 1
    sin_id = [item for item in secciones if item["ids"] == 0 and item["campos"] > 0]
    estructurales = [item for item in secciones if item["ids"] == 0 and item["campos"] == 0]
    return {"identificadas": tuple(identificados), "tituladas": tuple(sin_id),
            "contenedores": tuple(item["titulo"] for item in secciones if item["ids"] > 0),
            "estructurales": tuple(item["titulo"] for item in estructurales),
            "claves": tuple([item["clave"] for item in identificados] +
                            [item["titulo"] for item in sin_id])}


def _e(clase: str, por_que: str, *, depende_de: tuple = (), ya_autorizado: str | None = None,
       fuente: str | None = None, residuo: str | None = None, sustituida_por: tuple = ()) -> dict:
    """Una entrada clasificada. `residuo` es lo que la clase NO cubre, y es el campo que evita una media verdad."""
    return {"clase": clase, "por_que": por_que, "depende_de": tuple(depende_de),
            "ya_autorizado": ya_autorizado, "fuente": fuente, "residuo": residuo,
            "sustituida_por": tuple(sustituida_por)}


# == la clasificación ==============================================================================================
# Una entrada por fila del registro. El `por_que` cita la fuente que la mueve; `depende_de` nombra las entradas de
# las que depende y `residuo` lo que su clase deja fuera. Nada se borra: una entrada resuelta conserva su fila.
CLASIFICACION: dict = {
    # -- 1. paquete clínico ----------------------------------------------------------------------------------
    "C-D0": _e(RESUELTA, "el apartado 3 resuelve D0: estados de llegada individuales, empezando por los "
                         "candidatos ya medidos de los dos pacientes de GI, y la deuda de oxígeno no se deduce "
                         "sólo del lactato. La implementación ya estaba hecha y probada; lo que faltaba era la "
                         "posición, y es la que el mandato da.",
               fuente=M_D, residuo="ninguna magnitud queda aprobada como calibración clínica: la banda sigue "
                                   "siendo candidata y la dirección del desajuste medido (corto en 108 de 117 "
                                   "minutos) sigue sin revisión docente de trayectorias."),
    "C-D1": _e(RESUELTA, "el apartado 3 resuelve D1: separar frecuencia observada, basal, compensación simpática, "
                         "reserva cronotrópica, conducción y escape. La premisa de que exigía una Enmienda ya "
                         "había resultado falsa al medirla, así que la resolución no reabre ninguna ganancia "
                         "certificada.",
               depende_de=("C-D0",), fuente=M_D,
               residuo="la separación en seis términos es trabajo nuevo, no una fila cerrada: autorizada, no hecha."),
    "C-D2": _e(RESUELTA, "el apartado 3 resuelve D2: desarrollar la respiración desde la fisiología ácido-base y "
                         "ventilatoria, respetando las demás causas de taquipnea —que es exactamente la fracción "
                         "de la taquipnea de llegada que esta fila pedía decidir.",
               depende_de=("C-D0", "GI-D3"), fuente=M_D,
               residuo="la fracción atribuible a la acidemia queda acotada por la instrucción, no numerada."),
    "C-D3": _e(RESUELTA, "el apartado 3 resuelve D3: separar saturación, contenido arterial y entrega tisular, y "
                         "«en GI aislada no debe existir una caída de saturación simplemente porque disminuya la "
                         "hemoglobina». Es lo que la fila recomendaba y lo que el ciclo `phase-5-gi` ya había "
                         "dejado `RESUELTO_EFECTIVAMENTE`: la SpO₂ no se tocó.",
               fuente=M_D, residuo="ninguno; es la única de las nueve que no depende de magnitud ni aprobación."),
    "C-D4": _e(RESUELTA, "el apartado 3 resuelve D4: una lectura común de consciencia basada en mecanismos "
                         "específicos por causa. El apartado 2 añade que el destino es que perfusión y consciencia "
                         "emerjan del estado fisiológico común por sus respectivos mecanismos.",
               depende_de=("C-L1", "TR-4"), fuente=M_D,
               residuo="`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta, y la unificación no se puede juzgar "
                       "sobre la paciente de 72 años, que no mueve la consciencia en ninguna condición."),
    "C-D5": _e(RESUELTA, "el encargo de hoy declara D5 resuelta. La fila pedía revisar la respuesta del gasto a "
                         "precarga frente a poscarga, no subir la ganancia del relleno, y protegía el signo.",
               depende_de=("TR-3", "TR-4"), fuente=M_D,
               residuo="el literal de la resolución de D5 no se leyó en esta reconciliación (ver "
                       "`LITERAL_NO_LEIDO`); y no hay ancla publicada por litro, así que la magnitud sigue "
                       "siendo modelado y la ganancia sigue `CANDIDATE`."),
    "C-D6": _e(RESUELTA, "el encargo de hoy declara D6 resuelta. La alternativa (c) —hemostasia con fracción "
                         "residual y resangrado— está implementada y probada tras `MRS_PHASE5_GI_SOURCE_CONTROL`, "
                         "apagada por omisión, sin ajustar ningún número.",
               depende_de=("C-D0", "C-D4"), fuente=M_D,
               residuo="el literal no se leyó; y la advertencia material de la propia fila sigue en pie: la "
                       "puerta de gastroenterología es alcanzable en la página viva y nunca fue revisada "
                       "(`TD-377`). Cablear el rediseño en la autoridad viva sigue sin hacerse."),
    "C-D7": _e(RESUELTA, "el encargo de hoy declara D7 resuelta. La fila la dejaba `ABIERTO` a propósito, "
                         "dependiente de la escala absoluta de la tasa, que sólo se identifica junto con la de "
                         "presión.",
               depende_de=("C-D6", "C-D13"), fuente=M_D,
               residuo="el literal no se leyó; y acoplar la pérdida a la presión cambia a la vez el significado "
                       "de las ocho trayectorias con vasopresor y volumen insuficiente."),
    "C-D8": _e(RESUELTA, "el encargo de hoy declara D8 resuelta. El invariante heredado compara la entrega "
                         "relativa a la de llegada con una demanda relativa al reposo: dos unidades. La fila "
                         "recomendaba (a) —dejarlo, con el invariante propio corriendo al lado— porque corregirlo "
                         "en el sitio invalidaría la procedencia de un registro sellado.",
               depende_de=("C-D0",), fuente=M_D,
               residuo="el literal no se leyó; si la resolución fuese (b), exige una sucesión declarada del "
                       "conjunto de la etapa 3B, no una edición en el sitio."),
    "C-L1": _e(CLINICA, "las tres limitaciones siguen declaradas y ninguna autoridad depende de ellas. "
                        "`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta** en `CLAUDE.md` al 2026-12-29, y "
                        "las otras dos, monitoreadas y sin recalibración.",
               depende_de=("C-D4", "TR-4")),

    # -- 2. paquete docente y curricular ---------------------------------------------------------------------
    "E-C1": _e(RESUELTA, "el apartado 8 aprueba el marco de Medicina de Urgencia «para lectura formativa en el "
                         "entorno correspondiente, sin conceder evaluación sumativa ni certificación de "
                         "competencias». Es la alternativa (a) sola, que es lo que la fila recomendaba, y deja "
                         "(b) expresamente no concedida: las dos decisiones siguen siendo dos.",
               fuente=M_CURRICULO,
               residuo="la condición de diseño del propio apartado —que la lectura aparezca en el momento "
                       "educativo adecuado, sin contaminar el razonamiento inicial ni la reflexión previa a la "
                       "comparación— es parte de la aprobación, y la escalera de seis etapas sigue con S1 a S3 "
                       "`NOT_GRANTED`, de modo que S4 no se puede conceder sin salto."),
    "E-C2": _e(EDUCATIVA, "la vinculación comportamiento ↔ campo sigue abierta por su primera sub-decisión. "
                          "`TD-251` quedó reconciliada (FD-CURR4-05) y `TD-252` cerrada (FD-CURR4-02); lo que "
                          "queda es `TD-250`, la regla de combinación, medida y no adoptada. El apartado 8 **la "
                          "acota sin elegirla**: «la evidencia de ejecución no demuestra por sí sola razonamiento "
                          "o comprensión» descarta una de las dos respuestas, pero no fija la regla.",
               depende_de=("E-C1",), fuente=M_CURRICULO,
               residuo="los cuatro huecos restantes quedan declarados como huecos, que es lo correcto mientras no "
                       "se decidan."),
    "E-C3": _e(EDUCATIVA, "el apartado 8 confirma la conducta vigente —«no trates un documento no verificado como "
                          "fuente oficial aprobada»— y conserva a Interna y Hospital Medicine como marcos "
                          "diferenciados y provisionales. La verificación en sí sigue sin hacerse y ninguno de sus "
                          "seis pasos lo puede dar una máquina.",
               depende_de=("U-3",), fuente=M_CURRICULO,
               residuo="la preparación está hecha y autorizada (`curricular_source_verification.attest` construye "
                       "la declaración y no la registra); falta quién abre el documento."),

    # -- 3. datos y registros --------------------------------------------------------------------------------
    "R-1": _e(DIFERIDA, "el apartado 9 mantiene pospuesta la política institucional definitiva de retención y "
                        "ordena usar datos sintéticos para desarrollo. La fila ya decía «pendiente por indicación "
                        "expresa tuya»; hoy se reconfirma.",
              fuente=M_REGISTRO,
              residuo="no detiene nada: la persistencia funciona, es idempotente, una versión nueva no "
                      "sobrescribe y los registros son legibles."),
    "R-2": _e(DIFERIDA, "el apartado 9 prohíbe expresamente «rellenos retroactivos masivos» y ampliar accesos a "
                        "encuentros ajenos sin la política correspondiente. El relleno bajo demanda —la "
                        "alternativa (a), ya implementada— no es un relleno masivo y sigue en pie; el relleno en "
                        "lote queda diferido con R-1.",
              depende_de=("R-1",), fuente=M_REGISTRO,
              residuo="la fila se conserva entera: diferir el lote no retira el mecanismo bajo demanda."),

    # -- 4. piloto -------------------------------------------------------------------------------------------
    "P-1": _e(DIFERIDA, "el piloto con residentes sigue **pospuesto, no cancelado**, con sus dos candidatos "
                        "preservados por SHA. Ninguna de las clases del apartado 9 la mueve.",
              depende_de=(), fuente=MANDATO,
              residuo="`TD-168` sigue abierta: `pilot-residents-v1` no es utilizable con residentes hasta "
                      "resolverla. Es la única fila cuyo bloqueo es total sobre sí misma y nulo sobre lo demás."),
    "P-2": _e(EXPERIMENTAL, "el apartado 8 autoriza «la generación de casos sintéticos, su ejecución experimental "
                            "y su revisión docente», que es la alternativa (a) de esta fila.",
              fuente=M_CURRICULO, ya_autorizado=M_CURRICULO,
              residuo="«su incorporación al banco para residentes requiere un procedimiento separado»: la "
                      "alternativa (b) sigue sin conceder, y ningún estado habilita el uso con residentes."),

    # -- 4b. fisiología --------------------------------------------------------------------------------------
    "F-1": _e(SUPERADA, "el ciclo `phase-5-mech` la partió en tres y midió cada parte: la fila original ya no es "
                        "la pregunta.",
              sustituida_por=("F-1a", "F-1b", "F-1c")),
    "F-2": _e(SUPERADA, "la fila se reformuló (`TD-384`) y la medición mostró que la palanca no es la reserva "
                        "sino la entrega de llegada, que es D0: resuelto D0 por el apartado 3, esta fila se "
                        "vuelve a medir, no se vuelve a preguntar.",
              depende_de=("C-D0",), sustituida_por=("F-2b",), fuente=M_D),
    "F-3": _e(SUPERADA, "la familia distributiva se eligió midiendo: anafilaxia quedó elegida como la "
                        "distributiva y su adaptador registrado (`TD-549`). La pregunta «abrir o no» ya no está "
                        "abierta.",
              sustituida_por=("seccion:magnitudes_tres_familias",)),
    "F-4": _e(CLINICA, "mapear las tres señales agudas sin ancla es, una por una, calibración clínica: no hay "
                       "ancla publicada por señal."),
    "F-1a": _e(RESUELTA, "resuelta en su dirección por `FD-MECH3-04`: la vía difusiva agrava y nunca inicia, y "
                         "los 120 minutos de carga cerebral sobre pacientes que compensaban pasaron a 0, sin "
                         "inventar ninguna magnitud.",
               residuo="su requisito —confirmarla sobre la embolia de 33 años— es lectura humana de trayectorias "
                       "y sigue en cero."),
    "F-1b": _e(CLINICA, "la magnitud del tramo saturado exige decidir contra qué PO2 de extremo capilar se mide "
                        "una extracción máxima. Alcanza sólo a los 122 minutos del ACS de tronco y la embolia de "
                        "61 años.",
               depende_de=("F-1c",)),
    "F-1c": _e(CLINICA, "fija el **orden** de dos decisiones clínicas y no su contenido: primero la reserva "
                        "vasodilatadora, porque elegir la composición antes sería elegirla sobre una extremidad "
                        "que la otra regla apaga."),
    "F-2b": _e(EXPERIMENTAL, "encender el par de desarrollo del canal del tono es selección experimental con "
                             "magnitud provisional, que el filtro del apartado 9 del 2026-12-22 ya autoriza: no "
                             "cambia ningún perfil y nada lo lee.",
               depende_de=("C-D1",), ya_autorizado=FILTRO,
               residuo="hay que leer el costo entero y tomarla junto con C-D1, porque el par mueve la FC en la "
                       "dirección contraria (baja 1,22 lpm)."),
    "F-5": _e(CLINICA, "si el costo de distribución regional es un costo que el simulador afirme depende de leer "
                       "un paciente con y sin vasopresor y de decidir si la perfusión regional merece ser una "
                       "cantidad aparte en régimen estacionario."),

    # -- 4b. familias ----------------------------------------------------------------------------------------
    "M-1": _e(EDUCATIVA, "el verificador real deja exactamente un problema y es el campo `reviewed`, que es la "
                         "firma docente. No falta medición: falta firma."),
    "M-2": _e(EDUCATIVA, "el alcance de esa oportunidad —la consciencia de la sala acompaña a la presión desde el "
                         "minuto 75 y sólo en el varón de 57— va en la misma firma.",
              depende_de=("M-1",)),
    "M-3": _e(CLINICA, "qué motor acierta en el relleno bajo transfusión es juicio clínico; con vasopresor solo "
                       "la medición ya está cerrada y no depende de esto.",
              depende_de=("C-D5",)),
    "M-4": _e(EDUCATIVA, "las 18 trayectorias del opioide están selladas, indexadas y verificadas, y **ninguna "
                         "persona docente las ha revisado**. La revisión por lotes es la que el mandato pide."),
    "M-5": _e(CLINICA, "el control más allá del minuto 20 del opioide es una decisión de modelado; la limitación "
                       "ya está declarada dentro del registro y las 18 trayectorias se revisan igual.",
              depende_de=("M-4",)),
    "M-6": _e(CLINICA, "los blancos del núcleo para ventilación no invasiva y descongestión son fisiología nueva: "
                       "encender el reclutamiento y elegir una tasa son dos magnitudes."),
    "M-7": _e(IMPLEMENTACION, "cuál compuerta es la de registro es metodología de **selección de familias "
                              "experimentales**, que el filtro del apartado 9 del 2026-12-22 ya autoriza. No se "
                              "vuelve a plantear como autorización.",
              ya_autorizado=FILTRO, sustituida_por=("seccion:familia_siguiente",),
              residuo="abrir la bradicardia arrastra el canal del potasio, que sí es clínico."),

    # -- 4b. razonamiento ------------------------------------------------------------------------------------
    "N-1": _e(IMPLEMENTACION, "**cambia de clase hoy**. La fila recomendaba «dejarlo por ahora» porque abrir una "
                              "casilla toca la pantalla del encuentro; el apartado 8 autoriza expresamente "
                              "«campos nuevos de captura cuando aporten evidencia que no exista en otros campos y "
                              "no conviertan el encuentro en un cuestionario paralelo». La casilla que pedía "
                              "`TD-280` existe desde el 2026-12-22 (`retrospective_capture`), apagada por "
                              "omisión: lo que faltaba era la autorización de ofrecerla.",
              fuente=M_CURRICULO, ya_autorizado=M_CURRICULO,
              residuo="la autorización es de la captura, no de su lectura curricular en pantalla, que sigue "
                      "condicionada al momento educativo de E-C1."),
    "N-2": _e(RESUELTA, "**cambia de clase hoy**, y en la dirección de no tocar los intentos. El apartado 9 "
                        "prohíbe los rellenos retroactivos masivos, de modo que reescribir la marca de los "
                        "intentos ya guardados queda descartado y la alternativa vigente es la que la fila "
                        "recomendaba: leer campo por campo. Lo que queda es que ninguna lectura trate la marca "
                        "del bloque como evidencia de retrospección.",
              fuente=M_REGISTRO, depende_de=("N-1",),
              residuo="`reflection_of` ya distingue a qué pregunta contesta cada respuesta; la marca del bloque "
                      "sigue en los intentos guardados y no se toca."),
    "N-3": _e(IMPLEMENTACION, "`TD-282` dice que con una casilla que mire hacia atrás esta deuda «se cierra "
                              "sola». Autorizada N-1, esta queda como trabajo, no como decisión.",
              depende_de=("N-1",), fuente=M_CURRICULO),
    "N-4": _e(DIFERIDA, "ampliar el material exige encuentros reales, y el piloto sigue pospuesto. La cota —un "
                        "solo par escrito por una persona— queda dicha.",
              depende_de=("P-1",)),

    # -- 4b. currículo y casos -------------------------------------------------------------------------------
    "U-1": _e(EDUCATIVA, "si el alcance de uso de hoy **es** la etapa 4 es exactamente la pregunta que la "
                         "aprobación de E-C1 pone sobre la mesa: la etapa 4 es `S4_FORMATIVE_USE` y su "
                         "correspondencia con `APPROVED_FOR_FORMATIVE_READING` ya está declarada, pero la "
                         "escalera no admite saltos y S1 a S3 siguen `NOT_GRANTED`.",
              depende_de=("E-C1",), fuente=M_CURRICULO,
              residuo="**contradicción nueva, medida**: el registro honraría la aprobación de hoy y la escalera "
                      "la rechazaría por salto. No se elige aquí."),
    "U-2": _e(IMPLEMENTACION, "**cambia de clase hoy**. El apartado 8 pide «preparar su firma y procedencia "
                              "versionadas», que es la primera mitad de esta fila; persistirlas sigue yendo con "
                              "R-1.",
              depende_de=("E-C1", "R-1"), fuente=M_CURRICULO, ya_autorizado=M_CURRICULO,
              residuo="la persistencia y la firma almacenada siguen diferidas con la política de retención."),
    "U-3": _e(EDUCATIVA, "`V1` —qué documento es **el** documento— es decisión docente, y `V2` a `V5` exigen que "
                         "una persona abra el PDF. Cero campos suministrables por máquina.",
              depende_de=("E-C3",)),
    "U-4": _e(CLINICA, "escribir frases clínicas nuevas para una familia es juicio clínico sobre lo escrito."),
    "U-5": _e(EXPERIMENTAL, "el apartado 8 autoriza la revisión docente de los casos sintéticos, que es lo que "
                            "esta fila necesitaba; la primera revisión fuera del simulador sigue siendo la "
                            "recomendada y no toca `clinical_cases.py`.",
              depende_de=("P-2",), ya_autorizado=M_CURRICULO,
              residuo="entrar al banco para residentes requiere el procedimiento separado de P-2."),
    "U-6": _e(IMPLEMENTACION, "regenerar el documento con su propia función es decisión de mantenimiento, ya "
                              "resuelta así y protegida por el bloque obligatorio del censo.",
              ya_autorizado=FILTRO),

    # -- 4b/4 enrutado ---------------------------------------------------------------------------------------
    "E-1": _e(RESUELTA, "resuelta por la decisión docente del 2026-12-22: el criterio es el cruce de las cinco "
                        "columnas (`FD-ROUTE2-01`), implementado y medido."),
    "E-2": _e(RESUELTA, "resuelta por la misma decisión: la firma de los dos lectores de la pantalla cambió de "
                        "forma reversible (`FD-ROUTE2-09`)."),
    "E-3": _e(IMPLEMENTACION, "qué hacer con el código muerto que el orden pone primero es mantenimiento.",
              ya_autorizado=FILTRO),
    "E-4": _e(IMPLEMENTACION, "cuándo deja de ser cierto `UNROUTED_DOMAIN_READERS_REMAIN` se contesta "
                              "completando el enrutado, y construir, conectar y verificar experimentalmente el "
                              "enrutado N1 ya está autorizado. Quedan 110 sitios.",
              ya_autorizado=FILTRO, depende_de=("E-5",),
              residuo="**activar** el enrutado sigue sujeto a las compuertas y no es esta fila."),
    "E-5": _e(IMPLEMENTACION, "`N3` —la persistencia— es una migración con versión, es decir arquitectura "
                              "reversible, y por el filtro del apartado 9 ya está autorizada. `N4` —el sellado— "
                              "no: exige una sucesión declarada y es garantía histórica, que sigue siendo del "
                              "usuario.",
              ya_autorizado=FILTRO,
              residuo="`N4` queda fuera de la autorización: una sucesión declarada del sellado es decisión suya."),
    "E-6": _e(IMPLEMENTACION, "si la columna honesta es «alcanza la vista» es decisión de método dentro de un "
                              "enrutado ya autorizado: ordena dentro de un lote y no decide el lote.",
              ya_autorizado=FILTRO),
    "E-7": _e(EDUCATIVA, "si la marca de procedencia debe verse, y con qué texto, es revisión docente del texto: "
                         "es lo primero que distinguiría, en la sala, quién escribió una cifra. El interruptor "
                         "está apagado por omisión."),
    "E-8": _e(IMPLEMENTACION, "escribir la procedencia dentro del evento almacenado es tocar la persistencia, que "
                              "es `N3`: va con E-5 y bajo su misma autorización.",
              depende_de=("E-5",), ya_autorizado=FILTRO),

    # -- 4c. cadena curricular -------------------------------------------------------------------------------
    "U-7": _e(RESUELTA, "**cambia de clase hoy**. `may_be_shown` era falso para los tres programas porque ninguno "
                        "estaba aprobado; el apartado 8 aprueba Medicina de Urgencia para lectura formativa, y "
                        "añade la mitad que la fila nombraba aparte —a quién y en qué momento— como condición de "
                        "diseño: en el momento educativo adecuado, sin contaminar el razonamiento inicial ni la "
                        "reflexión previa a la comparación.",
              depende_de=("E-C1",), fuente=M_CURRICULO,
              residuo="sólo para Urgencia: Interna y Hospital Medicine siguen provisionales y la capa de lectura "
                      "las sigue rechazando contra evidencia real."),
    "U-8": _e(EDUCATIVA, "el nivel que describe el documento sólo está en 3 de 11 competencias, y antes de "
                         "mapear las ocho hay que decidir si ese eje sirve para algo que el año de formación no "
                         "sirva ya. Es trabajo de mapeo con el PDF delante."),
    "U-9": _e(CLINICA, "qué cuenta como «nombrar» un antecedente es juicio clínico; los dos candidatos nuevos los "
                       "declaran vacíos y lo dicen en lo que requiere revisión."),
    "U-10": _e(EDUCATIVA, "hacer alcanzable una de las tres competencias sin contexto son dos decisiones "
                          "docentes, y la segunda toca el motor heredado que `curriculum.py` conserva «para la "
                          "migración»."),
    "U-11": _e(DIFERIDA, "que la revisión docente de un candidato deje rastro va con U-2 y R-1, pendientes por "
                         "indicación expresa.",
               depende_de=("R-1", "U-2")),
    "U-12": _e(IMPLEMENTACION, "comprobar la página encendida en un navegador es mantenimiento; apagada, el texto "
                               "visible es idéntico carácter por carácter al del árbol base.",
               ya_autorizado=FILTRO),

    # -- 4d. captura retrospectiva ---------------------------------------------------------------------------
    "Q-1": _e(IMPLEMENTACION, "**cambia de clase hoy**. El tramo abierto para la última decisión es capa de "
                              "lectura, y el apartado 8 pide que el Management Trace haga visible la relación "
                              "entre los siete eslabones: la evidencia más tardía del encuentro es hoy la que "
                              "peor se lee.",
              fuente=M_CURRICULO, depende_de=("N-1",)),
    "Q-2": _e(EDUCATIVA, "si una decisión intermedia sin contestar vuelve a ofrecerse es una decisión de "
                         "significado: volver a ofrecerla cambia «lo que vio justo después» por «lo que recuerda "
                         "haber visto», y entonces deja de ser evidencia de reevaluación."),
    "Q-3": _e(RESUELTA, "**cambia de clase hoy**. La fila decía «va con E-C1: el mismo tipo de concesión», y "
                        "separaba abrir la compuerta en desarrollo de conceder la lectura formativa. El apartado "
                        "8 concede las dos cosas: los campos de captura y la lectura formativa de Urgencia.",
              depende_de=("E-C1", "N-1"), fuente=M_CURRICULO,
              residuo="la lectura formativa queda concedida con su condición de momento; el instrumento de "
                      "evaluación sigue sin conceder."),
    "Q-4": _e(DIFERIDA, "si la lectura de los ocho pasos es una capa del almacén o una vista va con R-1, "
                        "pendiente por indicación expresa.",
              depende_de=("R-1",)),
    "Q-5": _e(IMPLEMENTACION, "ampliar el marcador del clasificador y el léxico del movimiento es mantenimiento "
                              "con su remedición al lado; con casilla propia el léxico dejó de sostener nada.",
              depende_de=("N-1",), ya_autorizado=FILTRO,
              residuo="ampliarlos reabre cifras ya publicadas de su propio ciclo: la remedición va con el cambio."),

    # -- 4e. encuentro completo ------------------------------------------------------------------------------
    "X-1": _e(EDUCATIVA, "alinear el criterio de desempate de la página con el de la tienda cambia lo que ve el "
                         "residente en un estado que no debería existir: es decisión docente."),
    "X-2": _e(EDUCATIVA, "que el registro aparezca tras la reflexión y no tras el encuentro es una decisión "
                         "docente sobre qué significa «encuentro cerrado». Se cruza con la condición de momento "
                         "de hoy, que ordena la lectura curricular **después** de la reflexión: ordenar la "
                         "lectura no decide cuándo existe el registro.",
              depende_de=("E-C1",)),
    "X-3": _e(DIFERIDA, "que una representación no guardada no se anuncie va con R-1: volver bloqueante la "
                        "escritura cambia el cierre del encuentro y distinguirlo en pantalla cambia la pantalla. "
                        "Medido con la escritura anulada, la pantalla del residente pasa igual.",
              depende_de=("R-1",)),

    # -- 4f. sexta familia -----------------------------------------------------------------------------------
    "S-1": _e(CLINICA, "la reserva de extracción decide si una fiebre cuesta algo y es una decisión **del "
                       "núcleo**, no de la familia: afecta a más de una a la vez.",
              depende_de=("C-D0", "F-2")),
    "S-2": _e(IMPLEMENTACION, "si la compuerta de secuencia única aplica a una familia que se abre sólo para "
                              "desarrollo en sombra es metodología de selección experimental de familias, ya "
                              "autorizada por el filtro.",
              ya_autorizado=FILTRO, depende_de=("M-7",)),
    "S-3": _e(CLINICA, "el escritor de la evolución del distrés respiratorio exige una magnitud que nadie ha "
                       "escrito, con su región y su revisión."),
    "S-4": _e(SUPERADA, "el ciclo de la séptima familia midió los dos acoplamientos que esta fila anticipaba y "
                        "les puso paciente y cifra: la fila queda sustituida por las tres que salieron de ahí.",
              sustituida_por=("C-D9", "C-D10", "C-D11")),

    # -- 4g. séptima familia ---------------------------------------------------------------------------------
    "C-D9": _e(CLINICA, "bajar la rodilla de la congestión por precarga es elegir una magnitud fisiológica, y la "
                        "fila pide pedirla **antes** de cualquier promoción, nunca junto con ella."),
    "C-D10": _e(CLINICA, "que el volumen administrado sume agua pulmonar cuando la enfermedad ya la escribe es "
                         "decisión clínica **y** de arquitectura del núcleo: exigiría una enmienda.",
               depende_de=("C-D9",)),
    "C-D11": _e(CLINICA, "las dos magnitudes de la regla del colapso son dos umbrales fisiológicos; hoy 0 de 10 "
                         "casos anclables la declaran y el perfil por omisión la tiene apagada.",
               sustituida_por=("seccion:regla_colapso",)),

    # -- 5. técnico ------------------------------------------------------------------------------------------
    "T-1": _e(IMPLEMENTACION, "la alternativa (a) —certificación exacta en el entorno de referencia y equivalencia "
                              "numérica multiplataforma con límites por magnitud— es la que el mandato ordena, y "
                              "(b) está excluida por él. No es una decisión pendiente: es trabajo con su "
                              "requisito escrito.",
              ya_autorizado=FILTRO,
              residuo="los límites deben declararse por campo y nunca como tolerancia global, y la magnitud de "
                      "una diferencia numérica no declara equivalencia clínica."),

    # -- transferencia del relleno capilar -------------------------------------------------------------------
    "TR-1": _e(SUPERADA, "el ciclo del 2026-12-29 midió que su premisa era parcialmente falsa —reciben 4 de 6, no "
                         "los seis— y la repartió: queda reconciliada dentro de TR-5.",
               sustituida_por=("TR-5",)),
    "TR-2": _e(SUPERADA, "el aislamiento está construido y medido como `GATE_NEUTRALITY_RESTORATION`; la pregunta "
                         "que quedaba es clínica y se trasladó a TR-4.",
               sustituida_por=("TR-4",)),
    "TR-3": _e(IMPLEMENTACION, "el apartado 2 autoriza «toda la implementación necesaria para la concesión de "
                               "autoridad de perfusión en desarrollo» y dice expresamente que no hace falta una "
                               "autorización técnica nueva para completar sus requisitos.",
               fuente=M_TR, ya_autorizado=M_TR, depende_de=("TR-4", "TR-5"),
               residuo="«La activación de la concesión real seguirá condicionada a sus cuatro requisitos técnicos "
                       "y cuatro requisitos docentes»: implementar sí, activar no."),
    "TR-4": _e(RESUELTA, "el apartado 2 aprueba la neutralidad transitoria de la compuerta de consciencia durante "
                         "la transferencia del relleno capilar, y dice que es **una solución transitoria de "
                         "integración, no una afirmación fisiológica definitiva**.",
               fuente=M_TR,
               residuo="el destino declarado —que perfusión y consciencia emerjan del estado fisiológico común "
                       "por sus respectivos mecanismos— sigue sin implementar, y "
                       "`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta."),
    "TR-5": _e(RESUELTA, "el apartado 2 aprueba conservar sin modificaciones innecesarias los tres lectores que "
                         "reciben correctamente el valor común y resolver los otros tres según su función, más la "
                         "re-aserción del observable por minuto comprometido y el aislamiento de autoridades "
                         "dentro de la transacción.",
               fuente=M_TR,
               residuo="la sucesión declarada del cierre de la Fase 2 queda descartada por innecesaria, no "
                       "concedida: si alguna vez se abre, sigue exigiendo el cierre reconstruible byte a byte."),

    # -- balance intravascular -------------------------------------------------------------------------------
    "C-D12": _e(RESUELTA, "el encargo de hoy declara C-D12 resuelta. La fila recomendaba (a) —declarar la "
                          "asimetría de retención como limitación vigente— hasta que hubiera revisión docente.",
                fuente=MANDATO, depende_de=("C-D13",),
                residuo="el literal no se leyó; (b) y (c) seguirían siendo elegir magnitudes y reabrirían la "
                        "calibración de presión de GI, hoy cerrada para desarrollo."),
    "C-D13": _e(RESUELTA, "el encargo de hoy declara C-D13 resuelta. La fila recomendaba (a) —enseñar el "
                          "deterioro alargando el reloj—, la única que no elige ninguna cifra y no reabre C-D7.",
                fuente=MANDATO,
                residuo="el literal no se leyó; qué horizonte muestra el paquete docente sigue siendo lo que "
                        "cambia, no la fisiología."),
    "C-D14": _e(RESUELTA, "el encargo de hoy declara C-D14 resuelta. La fila recomendaba (b) —adoptar el lector "
                          "sucesor con `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE` y declarar exactamente dos "
                          "entradas— sin tocar la garantía histórica ni el *golden* sellado.",
                fuente=MANDATO, depende_de=("C-D3",),
                residuo="el literal no se leyó; cada diferencia declarada sigue exigiendo su dirección "
                        "comprometida de antemano, su fundamento y la referencia de una revisión de trayectoria."),

    # -- cinetica de fluidos, severidades y diferencias deliberadas (etapa del 2026-12-29) ------------------
    "C-D15": _e(CLINICA, "cual de los dos nucleos de retencion es el de esta familia. Medido: el punto anterior "
                         "del par retiene 5,000 % asintotico y el de la instantanea que la autoridad viva de "
                         "presion de GI ejecuta retiene 3,516 %, de modo que lo publicado en la etapa anterior "
                         "mide el nucleo que la autoridad NO corre.",
                depende_de=("C-D16",),
                residuo="la consecuencia clinica es PAM 33 frente a PAM 72 a las dos horas tras la misma orden. "
                        "Alinear el estudio con el nucleo ratificado parece inocuo y moveria el 5,00 % publicado "
                        "de los informes de la etapa anterior sin revision humana."),
    "C-D16": _e(IMPLEMENTACION, "que hecho puede fijar una decision de retencion. Medido: el asintota fija solo "
                                "el producto de la eficiencia por el complemento del reparto, asi que tres triples "
                                "con el mismo 5,00 % difieren 338,6 mL en el minuto 15 sobre el mismo litro.",
                fuente=MANDATO,
                residuo="la decision docente puede dar dos hechos -cuanto queda y en cuanto tiempo-, nunca tres "
                        "numeros. No cambia ninguna cifra: cambia la forma de la pregunta."),
    "C-D17": _e(CLINICA, "si la fraccion residual tras la hemostasia debe permitir una estabilizacion verdadera. "
                         "Medido: con la fraccion actual la perdida nunca se detiene y la estabilizacion salio 0 "
                         "veces en 288 corridas, mientras las otras cuatro clases si emergieron.",
                depende_de=("C-D7",),
                residuo="lo que el mecanismo produce hoy es el contraste entre una pantalla quieta una hora y un "
                        "libro que sigue drenando: 9 de 50 y 15 de 64 cursos que terminan peor que su llegada."),
    "C-D18": _e(EDUCATIVA, "conceder o no las dos entradas de diferencia deliberada. A cada una le falta "
                           "exactamente un motivo, y es el que ninguna medicion fabrica: la revision docente de "
                           "una trayectoria que cargue esa diferencia.",
                depende_de=("C-D14",),
                residuo="la divergencia de la saturacion es exactamente 0,0 en las diez trayectorias y la garantia "
                        "historica la bloquea igual, porque nunca lee el tamano de la diferencia: concederla no "
                        "desbloquearia ninguna divergencia existente."),

    # -- las demas familias (etapa del 2026-12-29, punto 6 del mandato) -------------------------------------
    "C-D19": _e(CLINICA, "el punto de la conduccion por potasio, dicho en dos potasios y no en milivoltios por "
                         "milimol. Medido: las dos lecturas del nucleo no son dos mecanismos irreconciliables sino "
                         "la MISMA forma de dos parametros -rejilla de 76 puntos, error por debajo de 4e-16-, "
                         "donde cada una explora el eje que la otra deja quieto.",
                depende_de=("C-D20",),
                residuo="dicho como frase clinica, la discrepancia es 'la conduccion se detiene a 8,0 mmol/L' "
                        "frente a 'a 15,5'. Los tres testigos de una capa caen dentro de la region y los tres de "
                        "la otra fuera, por el alcance y no por el inicio. Ningun punto elegido."),
    "C-D20": _e(RESUELTA, "**cambia de clase el 2026-12-30**. Lo que media la lectura anterior sigue en pie: la "
                          "localizacion esta declarada donde no hay bloqueo -infranodal en los cuatro pacientes, "
                          "tres de ellos con bloqueo en falso- y de ese campo depende si la atropina contribuye. La "
                          "direccion del usuario es la alternativa (b): no usar una localizacion de bloqueo "
                          "estructural como si existiera bloqueo cuando el caso declara que no existe. Implementada en la capa, con tres estados y no dos -un spec que "
                          "NO declara la clave conserva su lectura nodal-, y medido que no mueve ninguna cifra de "
                          "ningun paciente: los cuatro siguen en su frecuencia de escape declarada.",
                fuente=DIRECCIONES,
                residuo="lo que compra la atropina sin bloqueo estructural declarado NO esta en el arbol: el cero "
                        "pasa a llevar un motivo nombrado en vez de una premisa que el caso niega, y que compre "
                        "algo es C-D26. La unica magnitud del modulo se decidio para el bloqueo nodal de un infarto "
                        "inferior y no tiene fundamento fuera de el."),
    "C-D21": _e(CLINICA, "dos causas farmacologicas escriben el mismo campo y las distingue un testigo, no un "
                         "mecanismo; el glucagon no tiene canal; y el calcio es accion definitiva de tres causas "
                         "con tres mecanismos, de los que la capa de membrana modela uno.",
                depende_de=("C-D19",),
                residuo="darle canal propio al glucagon es una Enmienda del nucleo: queda dicho y NO abierto."),
    "C-D22": _e(RESUELTA, "cual mitad del producto de GI se declara primero. El mandato de hoy ya fija el orden: "
                          "resolver la entrega de llegada antes de fijar la reserva de extraccion.",
                fuente=MANDATO, depende_de=("C-D0",),
                residuo="la medicion respalda ese orden en vez de solo obedecerlo: el inventario ancla la entrega "
                        "de llegada con 8 filas y la reserva con 0, que no esta ni entre los 17 parametros. Con el "
                        "producto fijo, mover la reserva de 1,0 a 3,0 deja deficit, deuda y presion media identicos "
                        "en los 61 minutos y cambia UNA etiqueta en UN minuto. El valor sigue siendo clinico."),
    "C-D23": _e(CLINICA, "el limite inferior de autorregulacion. Es el eslabon que la precedencia del mandato no "
                         "nombra y que va DELANTE de los dos que si nombra: las tres reglas de reserva "
                         "vasodilatadora son indistinguibles en 15 de 15 casos a los 60 minutos, y cuantos "
                         "pacientes las distinguen lo decide este limite, que el candidato declara debilmente "
                         "identificado.",
                depende_de=("C-D23_NOTA",) if False else (),
                residuo="sin desaturar a nadie las tres coinciden en 44 de 45 lecturas; en la unica que las separa "
                        "dos de las tres ponen a un paciente hipoxemico e hipotenso por encima de su propio basal. "
                        "La cadena tiene tres eslabones, no dos, y ninguno esta elegido."),

    # -- lo que las cinco direcciones del 2026-12-30 dejaron abierto -----------------------------------------
    "C-D24": _e(CLINICA, "el punto DENTRO de la banda de entrega de llegada de GI, que es mas estrecho que C-D22. "
                         "Medido: lo que el arbol tiene de esa mitad es una banda -[0,6; 1,0], punto medio 0,85, "
                         "CANDIDATE- y es IDENTICA para los dos pacientes aunque sus ocho filas de evidencia "
                         "difieran, de modo que declarar su punto medio en los dos deja la deuda de oxigeno "
                         "identica a nueve decimales con hemoglobinas distintas. El punto que corre es 1,0, el "
                         "borde superior, con el adaptador registrado sin declarar nada.",
                depende_de=("C-D22",),
                residuo="moverse de un borde al otro multiplica por 5,1 la deuda de oxigeno y mueve 4,45 lpm la "
                        "frecuencia, y NO mueve la presion. Resuelta la entrega, la reserva es aritmetica y deja "
                        "de preguntar nada: por eso la precedencia del mandato se sostiene medida. TD-790."),
    "C-D25": _e(CLINICA, "el TRAMO del limite inferior de autorregulacion, y si el limite se lee por paciente. "
                         "Medido sin parametro libre: un paciente distingue las tres reglas exactamente cuando su "
                         "propia PAM esta por debajo del limite, asi que los seis conteos publicados se reproducen "
                         "contando PAM -dos rutas independientes, la misma cuenta- y el punto de quiebre de un "
                         "paciente es su propia PAM.",
                depende_de=("C-D23",),
                residuo="la respuesta es constante dentro de cada tramo, y los tres testigos caen en tramos de "
                        "53,91 / 6,68 / 2,40 mmHg: elegir un numero dentro de un tramo no elige nada y el testigo "
                        "alto es el mas fragil de los tres. La hipertension cronica esta declarada en 5 de 15 "
                        "casos y no la lee nada, con uno a los 60 minutos y dos a los 120 dentro de la ventana en "
                        "que los testigos discrepan. Cuanto desplaza el limite NO esta en el arbol. TD-791."),
    "C-D26": _e(CLINICA, "que compra la atropina en una bradicardia sin bloqueo estructural declarado. C-D20 queda "
                         "cerrada sin mover ninguna cifra, y lo que cambia es el motivo: el cero pasa a llevar un "
                         "nombre en vez de una premisa que el caso niega.",
                depende_de=("C-D20",),
                residuo="la unica magnitud del modulo son los 18 latidos de la primera dosis, decididos para el "
                        "bloqueo nodal de un infarto inferior y sin fundamento fuera de el: reutilizarlos seria "
                        "precision artificial. En las dos intoxicaciones por farmaco la atropina ES un primer paso "
                        "razonable y hoy no contribuye nada, y ninguno de los tres casos la lleva entre sus "
                        "acciones definitivas. TD-792."),
    "C-D27": _e(CLINICA, "el reparto de cada causa farmacologica entre las DOS primitivas del eje cronotropico. "
                         "Medido: el nucleo ya tiene beta_blockade, que escala la respuesta simpatica, e "
                         "intrinsic_sinus_rate, que fija la base, y son IDENTIFICABLES -igualadas en el impulso de "
                         "llegada divergen hasta 17,13 y 19,61 lpm al triplicarlo, y con impulso cero el bloqueo "
                         "beta es invisible mientras la base se ve entera-, asi que diferenciar las dos causas NO "
                         "exige ninguna enmienda.",
                depende_de=("C-D21",),
                residuo="un bloqueante no dihidropiridinico de calcio hace las DOS cosas, asi que el reparto no es "
                        "uno por causa. Residuo nuevo: con la frecuencia intrinseca puesta en la de llegada, "
                        "ningun testigo publicado reproduce el arribo declarado -+5,22/+3,48/+1,74 en bb y "
                        "+6,50/+4,50/+2,50 en ccb- y solo el bloqueo completo lo cierra. El glucagon no tiene "
                        "primitiva y su canal propio es una Enmienda del nucleo: queda dicho y NO abierto. "
                        "TD-794."),

    # -- las cuatro que abrio la cola de familias el 2026-12-30 ----------------------------------------------
    "C-D28": _e(IMPLEMENTACION, "como se lee el SEGUNDO criterio de la cola, y por tanto cual es la cola. De los "
                                "seis criterios del mandato cinco tienen direccion obvia y este no: «mecanismos "
                                "comunes nuevos requeridos» se puede leer como COSTE (migrar lo que menos falta) o "
                                "como VALOR (migrar lo que mas mecanismo comun estrena), y la lectura CAMBIA la "
                                "cola: como coste la frontera son 7 familias y trauma queda fuera, como valor son 8 "
                                "y trauma entra. Las dos lecturas estan publicadas con su frontera y su orden, asi "
                                "que lo que falta es elegir la direccion, no medir nada. El mandato del 2026-12-30 "
                                "delega expresamente lo tecnico, arquitectonico y reversible.",
                fuente="mandato del 2026-12-30, punto 20",
                residuo="la propia fila pide una decision «docente y arquitectonica»: esta clase cubre la mitad "
                        "arquitectonica y NO ratifica la cola ante nadie. Bajo las dos lecturas la cabeza es la "
                        "misma (anaphylaxis), asi que elegir no desbloquea ninguna familia nueva: lo que desbloquea "
                        "es AFIRMAR cual es la siguiente. Nada ejecutable depende de ella, porque la cola es un "
                        "registro que ninguna pantalla lee y ningun motor consulta."),
    "C-D29": _e(CLINICA, "la ganancia de distres a pulsion respiratoria del asma. Medido: de las dos familias que el "
                         "motor heredado trata como insuficiencia respiratoria, el opioide publica su PaCO2 de "
                         "llegada exacta en sus dos casos y el asma publica EL PACIENTE CONTRARIO -el banco declara "
                         "asthma_24f hipocapnica (31 mmHg) y el nucleo la publica hipercapnica (48,69); asthma_49m "
                         "sale a 95,63 contra 51 declarados-. La causa esta localizada: el perfil lleva la mecanica "
                         "respiratoria encendida con distress_to_respiratory_drive_gain = None, asi que el distres "
                         "no se traduce en pulsion y el nucleo expresa 21,6 /min donde el caso declara 34. La "
                         "pneumonia si declara esa ganancia (1,5) y su error cae a +-1 mmHg.",
                residuo="la fila pide dos cosas que no son la misma: (a) declarar la ganancia es una MAGNITUD -fija "
                        "cuantos /min de pulsion produce un grado de distres, y de ahi sale toda la PaCO2 de la "
                        "familia- y (b) declarar que el mapeo certificado NO cubre la PaCO2 de llegada del asma es "
                        "un juicio clinico sobre una limitacion, no un numero. (c) apagar la mecanica respiratoria "
                        "perderia trabajo ya certificado. Nada ejecutable: la compuerta RECHAZA esos dos casos en "
                        "vez de publicarlos y la pantalla sigue mostrando el gas del motor heredado. TD-831."),
    "C-D30": _e(EDUCATIVA, "si la PaCO2 debe llegar a una pantalla, y por que camino. Medido: el nucleo la calcula "
                           "en clinical_core.derived.respiration() desde la Fase 7, pero Derived.to_dict() tiene 17 "
                           "campos y ninguno es paco2 ni ph, asi que el panel del laboratorio del candidato tampoco "
                           "la lleva; runtime_respiratory_view.py lo importan 15 modulos y LOS 15 son test_*; y "
                           "family_engine::_diagnostic recalcula el gas a pedido. El campo nuevo del sitio de "
                           "escritura le da destino, no lectores: 0 lectores de la aplicacion, ningun escritor "
                           "registrado y cinco bloqueos de autoridad que nunca quedan vacios. La clase es esta "
                           "porque la decision es, con las palabras del propio significado, «una decision docente "
                           "sobre metodologia, curriculo o LO QUE EL RESIDENTE VE»: la fila dice que (b) y (c) "
                           "cambian lo que ve el residente y exigen autorizacion docente que no esta concedida.",
                residuo="lo que esta clase NO cubre es que aqui la infraestructura si falta en una de las ramas: "
                        "(b), anadirla al derivado, exige una Enmienda del linaje con su candidato, su "
                        "certificacion y su plan de retiro, y (c) exige una concesion que nombre un dominio de "
                        "laboratorio. Es la mitad arquitectonica, y esta etapa no abre esa Enmienda. (a) -dejarla "
                        "como destino sin lector, igual que la hemoglobina y el lactato- no exige nada. Nada "
                        "ejecutable: lo que ve el residente no cambio y el valor del nucleo no sustituye al del "
                        "motor en ninguna pantalla. TD-833."),
    "C-D31": _e(CLINICA, "que mecanismos de una familia son comunes y cuales de la enfermedad. El mandato avisa: «no "
                         "traslades indiscriminadamente todas las constantes especificas de una enfermedad al "
                         "nucleo». Medido: la cifra C2 cuenta QUE FALTA y no QUE SE DEBE MOVER, y la cifra C6 "
                         "-dependencias heredadas retiradas- mide EJECUCION: de los 33 modulos raiz que "
                         "family_engine.py importa, 13 los ejecutan las doce familias, y entre los «exclusivos» "
                         "aparecen language (la capa de textos, que no es fisiologia) y preload_response "
                         "(mecanismo comun que el nucleo ya tiene). Clasificar los 33 modulo a modulo es justo la "
                         "frontera que el mandato reserva a la revision clinica humana.",
                residuo="la fila pide ademas la mitad arquitectonica -clasificar 33 modulos en fisiologia de la "
                        "enfermedad, mecanismo comun y presentacion- y esa mitad no es una magnitud: no hay ningun "
                        "numero que calibrar en ella, asi que esta entrada NO entra en las magnitudes pendientes. "
                        "Nada ejecutable: la cifra esta publicada con su limitacion y SOBREESTIMA en dos familias, "
                        "nunca subestima; hoy apenas discrimina, porque ocho de las once retiran exactamente una "
                        "dependencia. TD-830."),
    # *[2026-12-31, `TD-1100` y `TD-1101`: la rama `phase-14-next-family` abrio tres filas. Las tres son CLINICA: las
    #  tres piden una magnitud o un juicio clinico sobre una limitacion, y ninguna pide infraestructura que falte.]*
    "C-D32": _e(CLINICA, "donde se sienta un arribo hipovolemico de trauma en la curva de precarga. Medido: la "
                         "familia del trauma estrena el deficit de volumen de llegada EXPLICITO del nucleo -es la "
                         "primera del banco que declara Anchors.reference_preload_fraction, desde la cifra que su "
                         "sala ya tenia escrita (arrival_deficit 0,14 y 0,16), que cierra en 700,0 y 800,0 mL "
                         "exactos-, y lo que NO esta identificado es donde cae ese arribo en la curva: el punto "
                         "comprometido (arrival_preload_fraction 0,5, que el nucleo declara PROVISIONAL/TBD) da "
                         "~577 mL-eq de llenado, y a 145 mL/min una herida arterial lo vacia en 4 minutos, mientras "
                         "la sala llega al paro con un deficit del 50 % (2500 mL). Las escalas son inconmensurables: "
                         "GI pierde 2,5 mL/min y el trauma 145, un factor de 58.",
                residuo="elegir el testigo ES elegir una magnitud, y por eso no se eligio: los tres de "
                        "TRAUMA_ARRIVAL_PRELOAD_REGION estan construidos, corridos y publicados con sus cifras, y "
                        "REGION_STATUS dice con esas palabras que ninguno esta elegido. El efecto esta medido: con "
                        "torniquete al minuto 4 el arribo es IDENTICO en los tres y al minuto 4 la sistolica vale "
                        "0,3 / 83,5 / 95,4, unos 95 mmHg de separacion, y los tres completan 60 minutos. Nada "
                        "ejecutable: live = False, ninguna pantalla lee esta familia y la puntuacion no cambia. "
                        "TD-1100."),
    "C-D33": _e(CLINICA, "la compresion pulmonar del hemotorax no tiene escritor. Medido: un hemotorax pierde sangre "
                         "Y comprime el pulmon -lo declara la propia fila AMENDMENT_6_THORACIC de la matriz de "
                         "promocion-, pero el escritor de la familia emite un solo flujo (WHOLE_BLOOD_LOSS) y el "
                         "agua pulmonar no tiene escritor, de modo que la SpO2 del nucleo NO se mueve con el drenaje "
                         "toracico. La fila decia «no como paciente completo: la familia trauma no tiene "
                         "adaptador»; la razon cambio y la respuesta no, y la fila se reescribio para decir lo que "
                         "hoy es cierto.",
                residuo="la fila pide dos cosas distintas: (a) un escritor de agua pulmonar exige una MAGNITUD que "
                        "nadie ha fundamentado -la velocidad de reexpansion-, y el residual toracico de la sala "
                        "(0,55) ya dice que el control de la fuente y la recuperacion posterior son dos momentos; "
                        "(b) declarar que el mapeo cubre la perdida y no la compresion es un juicio clinico sobre "
                        "una limitacion, no un numero, y es lo que el registro hace hoy sin llamarlo limitacion "
                        "aprobada. Nada ejecutable: la saturacion que ve cualquiera sigue siendo la del motor "
                        "heredado. TD-1100."),
    "C-D34": _e(CLINICA, "si un arribo de trauma sin tratar debe detener la corrida del nucleo. Medido: sin tratar, "
                         "el nucleo DETIENE la corrida -«effective output reached zero while a pulse is present and "
                         "no declared terminal transition applied (the collapse rule is off or its criterion is not "
                         "met; threshold and dwell are TBD)»- al minuto 5 / 13 / 22 en el primer caso y 9 / 26 / 47 "
                         "en el segundo, para LOW / CENTER_REFERENCE / HIGH, y no por la misma razon: LOW y "
                         "CENTER_REFERENCE caen por gasto efectivo en cero y HIGH aguanta MAS y cae por la guarda del "
                         "volumen compartido. Con drenaje al minuto 8 el hemotorax NO SE SALVA, gana tiempo: LOW cae "
                         "igual al minuto 9, CENTER_REFERENCE pasa de 26 a 42 y HIGH completa los 60, porque "
                         "RESIDUAL_AFTER_CONTROL[«thoracic»] = 0,55 de la propia sala deja la fuente abierta. Aguas abajo, anchorable_by_the_development_rule suma dos rechazos "
                         "UnresolvedBoundary y reachable_by_the_development_rule sigue en 25 y no en 27, porque ese "
                         "sondeo corre 5 minutos SIN tratar.",
                residuo="la detencion es LA ENFERMEDAD y no un defecto, asi que (a) declarar la regla de colapso "
                        "elegiria las dos TBD del propio mensaje -umbral y permanencia- y no se recomienda; (b) "
                        "declararlo como limitacion nombrada no es un numero; y (c) cambiar el sondeo para que "
                        "trate antes de medir es ARQUITECTONICO y no toca fisiologia, pero mueve una cifra "
                        "publicada: es la mitad que esta clase no cubre. Nada ejecutable: las trayectorias TRATADAS "
                        "completan sus 60 minutos en los tres testigos, que es el caso que una revision docente "
                        "miraria. TD-1100."),

    # The four existing rows of the GI arrival and laboratory lines. These
    # classify decisions, not grant clinical approval or choose magnitudes.
    "C-D35": _e(CLINICA, "el registro del arribo conserva tres puntos y recomienda el ratificado sólo como "
                     "selección provisional de desarrollo; revisarlo con docentes sigue siendo distinto de certificar.",
                residuo="no se aprueba ninguna magnitud ni se declara validación clínica."),
    "C-D36": _e(IMPLEMENTACION, "FD-RATE-17 exige que escala, perfil y tasa viajen juntos; la guarda de atomicidad "
                          "es arquitectónica y no elige valores de paciente.",
                residuo="la clasificación no afirma que la guarda ya esté implementada."),
    "C-D37": _e(CLINICA, "el registro separa declarar volumen individual, derivarlo de datos ausentes y declarar "
                     "la limitación de familia; no hay ancla individual ni revisión docente.",
                residuo="no se inventa una volemia por paciente."),
    "C-D38": _e(IMPLEMENTACION, "la autorización posterior de desarrollo ordinario de GI comprende el canal de laboratorio; "
                          "la transferencia exige lectores efectivos, retiro del heredado y la compuerta real.",
                residuo="la autorización técnica no certifica el núcleo ni valida clínicamente las cifras."),

    # -- secuencia de los nueve dominios de GI ---------------------------------------------------------------
    "GI-D1": _e(CLINICA, "la caída de la hemoglobina en dos horas exige un ancla clínica de g/dL por hora de "
                         "hemorragia no controlada, **que el repositorio no tiene**. La fila además dice que "
                         "preguntarla por separado está mal planteado: va con GI-D2.",
                depende_de=("GI-D2", "GI-D5")),
    "GI-D2": _e(CLINICA, "la ganancia por unidad de glóbulos la fija el mismo ancla: una decisión sobre una fija "
                         "la otra, y las dos van al grupo A del paquete docente en la misma sesión.",
                depende_de=("GI-D1", "GI-D5")),
    "GI-D3": _e(EXPERIMENTAL, "**cambia de clase hoy**. El apartado 3 ordena «desarrollar la respiración desde la "
                              "fisiología ácido-base y ventilatoria», que es la alternativa (a) de esta fila y "
                              "descarta la (c), que era la de hoy sin decirlo. Desarrollar es desarrollar: las "
                              "ganancias quedan candidatas, no aprobadas.",
                fuente=M_D, depende_de=("C-D2", "GI-D5"), ya_autorizado=M_D,
                residuo="declarar las ganancias sigue siendo declarar magnitudes: exige la posición dentro de la "
                        "región candidata y una revisión docente de trayectorias con el gas moviéndose, hoy cero."),
    "GI-D4": _e(CLINICA, "si el lactato del núcleo es demasiado lento o el de la sala demasiado rápido exige un "
                         "ancla de mmol/L por hora de hipoperfusión, que el repositorio tampoco tiene.",
                depende_de=("GI-D5",),
                residuo="la fila lo cruza con el aclaramiento medido el 2026-12-28, que es otra línea de trabajo."),
    "GI-D5": _e(IMPLEMENTACION, "un sitio de escritura para los valores de laboratorio, paralelo al de "
                                "`observable`, es **arquitectura reversible**: no toca ningún módulo sellado, no "
                                "exige sucesión y resuelve los tres dominios de laboratorio a la vez. La propia "
                                "fila dice que por el filtro del apartado 9 podría estar ya autorizada; lo está.",
                ya_autorizado=FILTRO,
                residuo="fija el techo de integración de la familia: sin ella, cinco de los nueve dominios no "
                        "tienen dónde aterrizar."),
}

#: Las secciones sin identificador, con su título **exacto** tal como está en el registro. La clave corta es de
#: esta capa; el título es el del documento y una prueba comprueba que está ahí, byte por byte.
SECCIONES: dict = {
    "encuadre_r1_06": "Paquete de revisión docente · `R1-06` y las dos mitades de conducta del encuadre (2026-12-28)",
    "cerebro_mal_perfundido": ("Paquete de revisión clínica · Qué significa aquí que un cerebro esté mal "
                               "perfundido (2026-12-28)"),
    "contradiccion_casillas": "Contradicción entre fuentes, señalada y no resuelta (2026-12-28)",
    "familia_siguiente": "Qué familia se abre a continuación, y con qué criterio (2026-12-28)",
    "aclaramiento_lactato": "El aclaramiento del lactato no es observable dentro del encuentro (2026-12-28)",
    "lactato_reversible": "Qué parte del lactato de llegada es reversible",
    "magnitudes_tres_familias": "Si las magnitudes de anafilaxia, hipoglucemia y neumonía se mueven al núcleo común",
    "orden_cola_familias": "El criterio de orden de la cola de familias",
    "canales_consciencia": "Qué canales de consciencia reciben escritor propio",
    "regla_colapso": "La regla del colapso: si el mínimo sigue, y qué pasa con la entrega aislada",
    "conduccion_potasio": "La conducción y el potasio como mecanismos comunes candidatos",
    "observado_solo_por_ordenes": ("Si un comportamiento puede quedar observado sólo por las órdenes (`TD-250`, "
                                   "medido de nuevo el 2026-12-28)"),
    "dos_clasificadores_hueco": ("La contradicción entre los dos clasificadores de hueco (`TD-531`, viva en código "
                                 "el 2026-12-28)"),
    "casillas_encuadre": "Si las dos casillas de encuadre se ofrecen de verdad en el encuentro (2026-12-28)",
    "residual_toracico": "El residual torácico de 0,55 y el hemotórax que arresta igual (2026-12-28, `TD-558`)",
    "colico_renal": "El desenlace del control de la fuente del cólico renal infectado (2026-12-28, `TD-558`)",
    "deficit_volumen": "Si el lector del déficit de volumen declarado se enciende (2026-12-28, `TD-558`)",
}

CLASIFICACION_SECCIONES: dict = {
    "encuadre_r1_06": _e(EDUCATIVA, "si la reevaluación que el residente ya nombra sirve de evidencia para "
                                    "distinguir «el paciente respondió» de «el problema se resolvió» es decisión "
                                    "docente, y las dos fuentes del repositorio siguen contradiciéndose. Lo que "
                                    "el apartado 8 **sí** desbloquea es la mitad de conducta: una casilla donde "
                                    "el residente diga qué hizo con el traspaso ya es un campo de captura "
                                    "autorizado.",
                         depende_de=("dos_clasificadores_hueco", "casillas_encuadre"), fuente=M_CURRICULO,
                         residuo="el censo curricular de Urgencia sigue con dos cifras —29/4 sin las dos entradas "
                                 "de léxico, 31/2 con ellas— y seis pruebas rojas señaladas."),
    "cerebro_mal_perfundido": _e(CLINICA, "las cuatro preguntas exigen elegir una magnitud fisiológica o escribir "
                                          "dentro del núcleo certificado. La Enmienda 7 del 2026-12-29 declaró la "
                                          "procedencia del piso de llegada y las cinco causas, y midió que hoy "
                                          "llegan a tres destinos; eso **acota** las cuatro, no las contesta.",
                                 depende_de=("C-D4", "canales_consciencia")),
    "contradiccion_casillas": _e(RESUELTA, "**esta reconciliación la cierra, y es lo que más se mueve hoy.** La "
                                           "contradicción era que el punto 3 del mandato anterior pedía "
                                           "desarrollar las dos capacidades del encuadre y varias decisiones "
                                           "docentes vigentes cerraban exactamente esa puerta —«sin añadir "
                                           "ninguna casilla ni pregunta al encuentro»—. El apartado 8 de hoy "
                                           "**decide**: se autorizan campos nuevos de captura cuando aporten "
                                           "evidencia que no exista en otros campos y no conviertan el encuentro "
                                           "en un cuestionario paralelo. Es el criterio que faltaba, y no es una "
                                           "tercera versión: es la decisión que las dos fuentes pedían.",
                                 fuente=M_CURRICULO,
                                 residuo="el criterio decide **si** se puede añadir, no **qué** se añade: cada "
                                         "casilla sigue teniendo que demostrar que su evidencia no está en otro "
                                         "campo, y el texto en español aprobado sigue siendo docente."),
    "familia_siguiente": _e(IMPLEMENTACION, "ordenar la cola, registrar adaptadores escritos y elegir familias "
                                            "experimentales está autorizado por el filtro; lo que no lo está es "
                                            "el canal del potasio, que viaja en su propia entrada.",
                            ya_autorizado=FILTRO, depende_de=("conduccion_potasio", "orden_cola_familias", "M-7")),
    "aclaramiento_lactato": _e(CLINICA, "las tres preguntas son clínicas y de modelado, y ninguna se puede "
                                        "resolver midiendo. La línea 1 del mandato nombra producción y "
                                        "aclaramiento del lactato: desarrollar está autorizado, decidir la "
                                        "constante no.",
                               depende_de=("GI-D4", "lactato_reversible")),
    "lactato_reversible": _e(CLINICA, "la región en la que las dos conductas son correctas a la vez está medida "
                                      "—`[0,4 ; 1,6]`, idéntica en los dos casos— y no hay ningún punto elegido: "
                                      "`LOW`, `CENTER_REFERENCE` y `HIGH` son testigos de prueba.",
                             depende_de=("C-D0",)),
    "magnitudes_tres_familias": _e(CLINICA, "mover un parámetro al núcleo lo mete bajo el digesto certificado y "
                                            "exige una enmienda; dejarlo fuera las mantiene registradas y fuera "
                                            "de toda certificación. No es un bloqueo: es un techo.",
                                   depende_de=("F-3",)),
    "orden_cola_familias": _e(IMPLEMENTACION, "si la cola debe seguir ordenándose por vías comunes ya migradas es "
                                              "método de selección experimental, autorizado por el filtro: la "
                                              "medición muestra que premia a quien ya migró.",
                              ya_autorizado=FILTRO, depende_de=("M-7",)),
    "canales_consciencia": _e(CLINICA, "cuántos canales hay es la pregunta, y de eso depende si una intervención "
                                       "puede revertir lo que causó. La Enmienda 7 midió que hoy el sustrato no "
                                       "tiene canal y la depresión farmacológica comparte `N`, estático; elegir "
                                       "los canales sigue siendo clínico.",
                              depende_de=("C-D4", "F-4")),
    "regla_colapso": _e(CLINICA, "si la conjunción del colapso sigue siendo el mínimo, y qué pasa con la entrega "
                                 "aislada, son decisiones clínicas con sus cuatro alternativas medidas y ninguna "
                                 "elegida. La transición extrema del minuto 349 es parte de la misma decisión.",
                        depende_de=("C-D11",)),
    "conduccion_potasio": _e(EXPERIMENTAL, "**cambia de clase.** La conducción entró al núcleo como mecanismo "
                                           "común candidato en la Enmienda 6 del 2026-12-28 —bloqueo AV "
                                           "estructural, `CANDIDATE`, sin ninguna magnitud nueva—, que es "
                                           "exactamente lo que esta entrada proponía. El **potasio como canal** "
                                           "sigue sin escritor.",
                             residuo="el potasio sigue transportándose a tres sitios sin que ningún mecanismo lo "
                                     "lea, y `conduction_block_rule` está `UNSET`: que un adaptador la declare "
                                     "es decisión docente pendiente."),
    "observado_solo_por_ordenes": _e(EDUCATIVA, "si un comportamiento puede quedar `OBSERVED` sólo por `priority` "
                                                "y `action.orders` es metodología de observación. El apartado 8 "
                                                "**la acota y no la elige**: «la evidencia de ejecución no "
                                                "demuestra por sí sola razonamiento o comprensión» descarta "
                                                "contar eso como razonamiento, pero no dice si la regla es "
                                                "conjuntiva o si el producto debe decir que `OBSERVED` por "
                                                "órdenes significa «hizo algo compatible».",
                                     depende_de=("E-C2",), fuente=M_CURRICULO,
                                     residuo="adoptar la regla conjuntiva baja el conteo de `OBSERVED` en todo "
                                             "el repositorio y repunta varias guardas de cifras."),
    "dos_clasificadores_hueco": _e(EDUCATIVA, "cuál de las dos clasificaciones de los dos comportamientos de "
                                              "`R1-06` es la correcta sigue siendo decisión docente: las dos "
                                              "conviven en el árbol y `test_a4` fija las dos, de modo que la "
                                              "contradicción queda señalada y no resuelta por decreto.",
                                   depende_de=("encuadre_r1_06",)),
    "casillas_encuadre": _e(IMPLEMENTACION, "**cambia de clase hoy.** Lo que faltaba eran dos cosas: el texto en "
                                            "español aprobado y «la decisión de que dos casillas más en el "
                                            "encuentro no son un cuestionario paralelo». El apartado 8 da la "
                                            "segunda, con su criterio; el mecanismo ya está construido, medido y "
                                            "apagado.",
                            fuente=M_CURRICULO, ya_autorizado=M_CURRICULO,
                            residuo="el texto en español aprobado por docentes sigue siendo decisión docente, y "
                                    "sin él la compuerta no debería abrirse fuera de desarrollo."),
    "residual_toracico": _e(CLINICA, "si es clínicamente correcto que un hemotórax masivo arreste con cualquier "
                                     "manejo dentro de la hora modelada es juicio clínico sobre el residual de "
                                     "0,55 que el motor heredado declara."),
    "colico_renal": _e(CLINICA, "qué pasa cuando se descomprime la vía urinaria es una decisión clínica; "
                                "construirlo sin ella sería inventarla. El retraso de 60 minutos del antibiótico "
                                "frente a un encuentro de 60 minutos es la misma forma que `TD-352`.",
                       depende_de=("M-6",)),
    "deficit_volumen": _e(EXPERIMENTAL, "encender el lector del déficit de volumen declarado con "
                                        "`ML_EQ_PER_ML_LOST` provisional es selección experimental con "
                                        "sensibilidad ya medida y sin cambio de signo; el filtro la autoriza. Lo "
                                        "que la fila arrastraba —si la hemorragia digestiva recibe su propia "
                                        "severidad de llegada— lo resolvió D0.",
                          depende_de=("C-D0",), ya_autorizado=FILTRO,
                          residuo="el valor de `ML_EQ_PER_ML_LOST` sigue provisional y no elegido: experimental "
                                  "no es aprobación clínica."),
}

#: La entrada que **no se clasifica en una sola clase**, por mandato de `CLAUDE.md`. Vive en el registro de deuda,
#: no en el registro único, y se trae aquí porque el encargo la nombra: «no la resuelvas, clasifícala como lo que
#: es». Lo que es: dos lecturas del mismo defecto que llevan a dos clases distintas, y ninguna elegida.
CONTRADICCIONES: dict = {
    CONTRADICCION: {
        "que_es": ("La misma medición, leída de dos maneras. Ocho módulos publicados piden "
                    "`ADAPTERS[...].profile(\"committed\")`; el punto se llama `committed_default`, y antes del "
                    "fallo cerrado cualquier cadena desconocida devolvía en silencio el rincón superior. Medido "
                    "en `gi_bleed`, `\"committed\"` da el digesto de `upper` y `committed_default` el de "
                    "`midpoint`: **difieren**."),
        "lecturas": CONTRADICCION_LECTURAS,
        "clases_candidatas": (IMPLEMENTACION, EDUCATIVA),
        "elegida": None,
        "por_que_no_se_elige": ("Las dos son defendibles y llevan a resultados distintos. Si el literal era un "
                                 "error de tecleo, la corrección es la constante y las cifras publicadas estaban "
                                 "mal desde el principio; si esos arneses midieron, se revisaron y se publicaron "
                                 "con el rincón superior, sustituirlo cambia conclusiones ya asentadas sin que "
                                 "nadie lo haya decidido. `CLAUDE.md` prohíbe elegir en silencio y prohíbe "
                                 "inventar una tercera versión."),
        "estado_que_la_deja_decidible": ("`profile(\"upper\")` explícito, probado que no mueve ninguna cifra. No "
                                          "es una resolución: es el estado que la deja decidible."),
        "que_la_resuelve": ("Una decisión docente sobre si esos arneses debían medir el punto comprometido. Con la "
                             "respuesta, una de las dos deudas se cierra y la otra se ejecuta. Ninguna magnitud "
                             "nueva está en juego."),
        "fuente": "docs/REGISTRO_DEUDA_TECNICA.md, entradas `TD-660` y `TD-680 · continuación`",
    },
}


# == la lectura ====================================================================================================
def clasificacion() -> dict:
    """Las entradas clasificadas, identificadas y tituladas en un solo diccionario."""
    return {**CLASIFICACION, **CLASIFICACION_SECCIONES}


def reconciliacion(texto: str | None = None) -> dict:
    """El cruce entre lo que el registro tiene y lo que esta capa clasifica. **Falla cerrado por omisión.**

    `sin_clasificar` son las entradas que el registro tiene y esta capa no clasifica: si no está vacío, la
    reconciliación no cubre el registro y la prueba lo dice. `sobrantes` son las claves que esta capa clasifica y
    el registro no tiene: una entrada inventada o un identificador renombrado.
    """
    inv = inventario(texto)
    declarado = clasificacion()
    del_registro = [item["clave"] for item in inv["identificadas"]]
    titulos = {clave: SECCIONES[clave] for clave in SECCIONES}
    titulos_del_registro = [item["titulo"] for item in inv["tituladas"]]
    sin_clasificar = [clave for clave in del_registro if clave not in declarado]
    sin_clasificar += [titulo for titulo in titulos_del_registro
                       if titulo not in titulos.values()]
    sobrantes = [clave for clave in declarado
                 if clave not in del_registro and clave not in titulos]
    titulos_ausentes = [titulo for clave, titulo in titulos.items()
                        if titulo not in titulos_del_registro]
    por_clase: dict = {clase: [] for clase in CLASES}
    for clave, dato in declarado.items():
        por_clase[dato["clase"]].append(clave)
    return {
        "version": VERSION,
        "entradas_del_registro": len(del_registro) + len(titulos_del_registro),
        "identificadas": len(del_registro), "tituladas": len(titulos_del_registro),
        "clasificadas": len(declarado),
        "sin_clasificar": sorted(sin_clasificar),
        "sobrantes": sorted(sobrantes),
        "titulos_ausentes": sorted(titulos_ausentes),
        "por_clase": {clase: sorted(claves) for clase, claves in por_clase.items()},
        "conteo": {clase: len(claves) for clase, claves in por_clase.items()},
        "ya_autorizadas": sorted(clave for clave, dato in declarado.items() if dato["ya_autorizado"]),
        "con_residuo": sorted(clave for clave, dato in declarado.items() if dato["residuo"]),
        "contradicciones": {clave: dict(dato) for clave, dato in CONTRADICCIONES.items()},
        "estructurales_excluidas": list(inv["estructurales"]),
        "contenedores": list(inv["contenedores"]),
        "nada_se_borra": ("Ninguna entrada se retira del registro. Esta capa dice en qué clase queda cada una; el "
                           "registro sigue siendo la fuente y conserva su texto."),
    }


def dependencias() -> dict:
    """El grafo de dependencias entre entradas, y las que no dependen de ninguna otra.

    Una dependencia aquí significa «esta entrada no se puede resolver con sentido antes que aquélla», tal como la
    propia fila del registro lo dice. No se inventa ninguna: cada una sale del campo «Requisito» o del texto.
    """
    declarado = clasificacion()
    aristas = {clave: tuple(dato["depende_de"]) for clave, dato in declarado.items()}
    desconocidas = sorted({destino for origen in aristas.values() for destino in origen
                           if destino not in declarado and not destino.startswith("seccion:")})
    raices = sorted(clave for clave, destinos in aristas.items() if not destinos)
    entrantes: dict = {clave: 0 for clave in declarado}
    for destinos in aristas.values():
        for destino in destinos:
            if destino in entrantes:
                entrantes[destino] += 1
    reciprocas = {tuple(sorted((origen, destino))) for origen, destinos in aristas.items() for destino in destinos
                  if origen in aristas.get(destino, ())}
    declaradas = {tuple(sorted(par)) for par in PAREJAS_CONJUNTAS}
    return {"aristas": aristas, "destinos_desconocidos": desconocidas, "sin_dependencias": raices,
            "reciprocas": sorted(reciprocas), "parejas_conjuntas": sorted(declaradas),
            "reciprocas_no_declaradas": sorted(reciprocas - declaradas),
            "mas_dependidas": sorted(entrantes.items(), key=lambda par: (-par[1], par[0]))[:12],
            "cuenta": {clave: entrantes[clave] for clave in sorted(entrantes)}}


def cambios_de_clase() -> dict:
    """Las entradas que **cambian de clase** con el mandato de hoy, y por cuál de sus apartados.

    Es la respuesta al encargo: «esas entradas cambian de clase, no se borran». Se leen de la propia clasificación
    por el campo `fuente`, no de una lista aparte, para que no puedan discrepar.
    """
    declarado = clasificacion()
    por_fuente: dict = {}
    for clave, dato in declarado.items():
        fuente = dato.get("fuente")
        if fuente and MANDATO in str(fuente):
            por_fuente.setdefault(str(fuente), []).append(clave)
    nombradas = {clave: declarado[clave]["clase"] for clave in RESUELTAS_HOY if clave in declarado}
    no_resueltas = sorted(clave for clave, clase in nombradas.items() if clase != RESUELTA)
    return {"por_apartado": {fuente: sorted(claves) for fuente, claves in sorted(por_fuente.items())},
            "nombradas_por_el_encargo": nombradas,
            "nombradas_que_no_quedaron_resueltas": no_resueltas,
            "por_que_no_quedaron_resueltas": {clave: RESUELTAS_HOY_EN_OTRA_CLASE.get(clave)
                                              for clave in no_resueltas},
            "literal_no_leido": sorted(LITERAL_NO_LEIDO),
            "total": sorted({clave for claves in por_fuente.values() for clave in claves})}


# == el documento ==================================================================================================
def _fila(clave: str, dato: Mapping) -> str:
    titulo = SECCIONES.get(clave)
    nombre = f"`{clave}`" if titulo is None else f"«{titulo}»"
    depende = ", ".join(f"`{item}`" for item in dato["depende_de"]) or "—"
    sustituye = ", ".join(f"`{item}`" for item in dato["sustituida_por"])
    extra = f" Sustituida por {sustituye}." if sustituye else ""
    autorizado = f" **Autorización ya concedida:** {dato['ya_autorizado']}." if dato["ya_autorizado"] else ""
    residuo = f" **Lo que su clase no cubre:** {dato['residuo']}" if dato["residuo"] else ""
    return (f"| {nombre} | `{dato['clase']}` | {dato['por_que']}{extra}{autorizado}{residuo} | {depende} |")


def render(texto: str | None = None) -> str:
    """El documento de la reconciliación, generado. Se compara byte a byte con el archivo publicado."""
    informe = reconciliacion(texto)
    grafo = dependencias()
    cambios = cambios_de_clase()
    declarado = clasificacion()
    salida: list = []
    w = salida.append
    w("# Reconciliación del registro único de decisiones pendientes")
    w("")
    w("**Generado.** Este archivo lo produce `test_decision_reconciliation_analysis.render` y se compara byte a")
    w("byte con su generador: no se edita a mano. Apartado 9 del mandato del 2026-12-29.")
    w("")
    w("**Qué es.** La clasificación de **cada** entrada de `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` en una")
    w("de las siete clases que el mandato fija, con sus dependencias y con la autorización que ya tiene, para no")
    w("volver a pedirla. **Nada se borra:** el registro sigue siendo la fuente y conserva su texto; esto dice en")
    w("qué clase queda cada fila.")
    w("")
    w("**Qué no es.** No es una decisión, no concede nada, no toca fisiología, autoridad, el lector,")
    w("`clinical_core/`, `validation/`, los baselines ni ningún registro sellado, y no usa IA.")
    w("")
    w("## El inventario, leído del registro")
    w("")
    w(f"- entradas con identificador propio: **{informe['identificadas']}**")
    w(f"- secciones con los seis campos y sin identificador: **{informe['tituladas']}**")
    w(f"- **total: {informe['entradas_del_registro']}**, todas clasificadas")
    w(f"- secciones estructurales excluidas, por no llevar ni identificador ni campos de decisión: "
      f"{len(informe['estructurales_excluidas'])}")
    w("")
    w("El inventario se **lee** del documento y no se escribe a mano: una entrada nueva que esta capa no clasifique")
    w("deja la reconciliación incompleta y su prueba roja. Es la única forma de que el número signifique algo.")
    w("")
    w("## Las siete clases")
    w("")
    w("| Clase | Entradas | Qué dice | Qué **no** se sigue de ella |")
    w("|---|---|---|---|")
    for clase in CLASES:
        significado = SIGNIFICADO[clase]
        w(f"| `{clase}` ({significado['frase']}) | **{informe['conteo'][clase]}** | {significado['dice']} | "
          f"{significado['no_dice']} |")
    w("")
    w("## Lo que el mandato de hoy mueve")
    w("")
    w(f"De las {informe['entradas_del_registro']} entradas, **{len(cambios['total'])}** cambian de clase por un")
    w("apartado del mandato de hoy. Por apartado:")
    w("")
    for fuente, claves in cambios["por_apartado"].items():
        w(f"- **{fuente}**: {', '.join(f'`{clave}`' for clave in claves)}")
    w("")
    w("Las que el encargo nombra expresamente como resueltas —`TR-1` a `TR-5`, `D0` a `D8` y `C-D12` a `C-D14`—")
    w("cambian todas de clase, y ninguna se retira del registro. Tres no quedan en `RESUELTA_EXPLICITAMENTE`, y la")
    w("razón está declarada, no deducida:")
    w("")
    w("| Entrada | Clase en que queda | Por qué no es «resuelta explícitamente» |")
    w("|---|---|---|")
    for clave in cambios["nombradas_que_no_quedaron_resueltas"]:
        w(f"| `{clave}` | `{cambios['nombradas_por_el_encargo'][clave]}` | "
          f"{cambios['por_que_no_quedaron_resueltas'][clave]} |")
    w("")
    w("**Lo que no se leyó, dicho donde importa.** El apartado 3 del mandato llegó recortado a esta")
    w("reconciliación, de modo que las resoluciones de " + ", ".join(f"`{clave}`" for clave in sorted(LITERAL_NO_LEIDO)))
    w("se clasifican **por la instrucción del encargo** y no por su literal, que no se leyó. La clase es la que el")
    w("encargo indica; el texto de cada una cita lo que su propia fila recomendaba, no una frase del mandato que")
    w("esta capa no tiene delante.")
    w("")
    w("## La clasificación, entrada por entrada")
    w("")
    for clase in CLASES:
        claves = informe["por_clase"][clase]
        if not claves:
            continue
        w(f"### {SIGNIFICADO[clase]['frase'].capitalize()} — `{clase}` ({len(claves)})")
        w("")
        w("| Entrada | Clase | Por qué, y qué deja fuera | Depende de |")
        w("|---|---|---|---|")
        for clave in claves:
            w(_fila(clave, declarado[clave]))
        w("")
    w("## Dependencias entre decisiones")
    w("")
    w("Una dependencia es «esta entrada no se puede resolver con sentido antes que aquélla», y cada una sale del")
    w("campo **Requisito** de su propia fila. Las más dependidas, con cuántas entradas las esperan:")
    w("")
    w("| Entrada | Cuántas la esperan |")
    w("|---|---|")
    for clave, cuantas in grafo["mas_dependidas"]:
        if cuantas:
            w(f"| `{clave}` | {cuantas} |")
    w("")
    w(f"Entradas que no dependen de ninguna otra: **{len(grafo['sin_dependencias'])}**. Son las que se pueden tomar")
    w("en cualquier orden.")
    w("")
    w("**Las parejas que se deciden juntas.** Una dependencia en los dos sentidos no es un ciclo del grafo: es que")
    w("el propio registro dice que las dos se deciden a la vez. Son éstas, y no hay ninguna otra:")
    w("")
    w("| Pareja | Por qué van juntas |")
    w("|---|---|")
    for par in grafo["parejas_conjuntas"]:
        clave = next(key for key in PAREJAS_CONJUNTAS if tuple(sorted(key)) == par)
        w(f"| `{par[0]}` + `{par[1]}` | {PAREJAS_CONJUNTAS[clave]} |")
    w("")
    w("## Autorizaciones ya concedidas, que no se vuelven a pedir")
    w("")
    w("El mandato dice: «evita pedir nuevamente autorizaciones ya otorgadas». Estas entradas la tienen, con la")
    w("fuente que la concede:")
    w("")
    w("| Entrada | Dónde está su autorización |")
    w("|---|---|")
    for clave in informe["ya_autorizadas"]:
        nombre = f"`{clave}`" if clave not in SECCIONES else f"«{SECCIONES[clave]}»"
        w(f"| {nombre} | {declarado[clave]['ya_autorizado']} |")
    w("")
    w("## La contradicción que no se resuelve")
    w("")
    w("`CLAUDE.md` manda señalar una contradicción entre fuentes y pedir decisión, sin elegir en silencio ni crear")
    w("una tercera versión. Ésta es la única entrada de esta reconciliación **sin una sola clase**: tiene dos")
    w("candidatas y ninguna escogida.")
    w("")
    for clave, dato in CONTRADICCIONES.items():
        w(f"### {clave}")
        w("")
        w(f"**Qué es.** {dato['que_es']}")
        w("")
        w("| Deuda | Cómo lo lee | Qué recomienda | Clase a la que llevaría |")
        w("|---|---|---|---|")
        for deuda, lectura in dato["lecturas"].items():
            w(f"| `{deuda}` | {lectura['lee']} | {lectura['recomienda']} | `{lectura['clase_candidata']}` |")
        w("")
        w(f"**Por qué no se elige.** {dato['por_que_no_se_elige']}")
        w("")
        w(f"**El estado que la deja decidible.** {dato['estado_que_la_deja_decidible']}")
        w("")
        w(f"**Qué la resuelve.** {dato['que_la_resuelve']}")
        w("")
        w(f"**Fuente.** {dato['fuente']}")
        w("")
    w("## Lo que no cambia")
    w("")
    w("- `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.")
    w("- El piloto con residentes sigue **pospuesto, no cancelado**.")
    w("- La política institucional de retención sigue **pospuesta**, y con ella todo relleno retroactivo masivo y")
    w("  toda ampliación de accesos a encuentros ajenos.")
    w("- Ninguna magnitud provisional queda aprobada como calibración clínica: una decisión experimental **no "
      "equivale a una aprobación clínica**.")
    w("- Una decisión diferida **no se elimina del registro** ni detiene ninguna línea independiente.")
    w("")
    return "\n".join(salida) + "\n"


DOCUMENTO = RAIZ / "docs" / "PHASE10_RECONCILIACION_REGISTRO_UNICO.md"
