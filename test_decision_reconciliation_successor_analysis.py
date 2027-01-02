"""La reconciliación **sucesora**: una sola matriz sobre los DOS registros, y las siete clases del mandato de hoy.
Capa de proceso, **sólo lectura**.

Apartado 1 del mandato del 2026-12-30: «Reconcilia las contradicciones entre documentos mediante decisiones
sucesoras trazables. **No borres la historia ni mantengas artificialmente abiertas decisiones que ya fueron
resueltas.**»

POR QUÉ HAY UNA SUCESORA Y NO UNA CORRECCIÓN
--------------------------------------------
`DR-1` (`test_decision_reconciliation_analysis`) clasificó las **116** entradas del registro único en las siete
clases del mandato del 2026-12-29 y publicó `docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md`. Ese documento es un
**registro generado**: inmutable (FD-RECORD-01 a FD-RECORD-04). Esta capa no lo reescribe y no lo corrige. Lo
**nombra como antecesor**, lo reconstruye byte a byte en cada verificación y publica una **representación nueva**
con lo que el mandato de hoy añade. El antecesor sigue donde está, con su lectura del 2026-12-29 intacta.

QUÉ AÑADE, Y QUÉ NO
-------------------
Hace cuatro cosas:

1. **Cubre las deudas técnicas que el mandato nombra.** El mandato se refiere a 49 identificadores; `DR-1` clasifica
   43 y **seis no estaban en ninguna clase** porque viven sólo en `docs/REGISTRO_DEUDA_TECNICA.md`: `TD-250`,
   `TD-531`, `TD-623`, `TD-690`, `TD-803` y `TD-821`. No se mueven de registro y su contenido no se duplica: el
   registro de deuda sigue siendo la fuente de la deuda y el registro único la de las decisiones. Lo que esta capa
   hace es **leer los dos** y ponerlos en una sola tabla. Los encabezados se **leen** del registro de deuda; si uno
   se renombra o desaparece, la reconciliación **falla cerrado**.
2. **Reclasifica lo que ya estaba resuelto y seguía abierto.** Es el apartado 1 aplicado: dos entradas del registro
   único —las de `TD-250` y `TD-531`— quedaron resueltas por la decisión docente del 2026-12-28 (`TD-559` y
   `TD-560`, commit `23b952e3`, **posterior** al commit `f0b79cba` que escribió esas dos secciones), y `DR-1` las
   leía todavía como pendientes de validación educativa. Cada reclasificación **nombra la decisión sucesora** que la
   resuelve. Nada se borra: la fila sigue en el registro con su texto y aquí consta su clase nueva y la anterior.
3. **Mide la correspondencia entre las siete clases de `DR-1` y las siete del mandato de hoy**, que no están
   enunciadas igual, y **añade** las que faltaban como un eje declarado junto al de `DR-1`, de modo que las clases
   antiguas siguen siendo las de `DR-1` y se reconstruyen sin cambio. La correspondencia **no es exacta**, y eso es
   un resultado medido, no una opinión: dos clases de `DR-1` no tienen ninguna clase del mandato donde caer.
4. **Declara las premisas superadas** de dos entradas cuya clase NO cambia, para no repetir en la sucesora un motivo
   que una medición posterior dejó falso.

LO QUE NO HACE. No es una decisión, no concede nada, no resuelve ninguna contradicción clínica, no repara ninguna
deuda, no toca fisiología, autoridad, el lector, `clinical_core/`, `validation/`, los baselines ni ningún registro
sellado, no mueve una entrada de un registro al otro, no crea un tercer registro, no persiste nada, no usa IA y no
puntúa nada.

LO QUE NO SE LEYÓ, DICHO DONDE IMPORTA. De este mandato esta capa tiene **una** cláusula literal, la del apartado 1,
citada arriba. Lo demás llega por el encargo que la relata: qué resuelve o encauza cada una de las seis deudas, y
cuáles son las siete clases. Por eso ninguna entrada cita una frase del mandato que no esté en `LITERAL_LEIDO`, y
una prueba lo comprueba. Es la misma honestidad que `DR-1` llevaba escrita en `LITERAL_NO_LEIDO`.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Mapping

import test_decision_reconciliation_analysis as dr

RAIZ = Path(__file__).resolve().parent
DEUDA = dr.DEUDA
DOCUMENTO = RAIZ / "docs" / "PHASE12_RECONCILIACION_SUCESORA.md"

VERSION = "DR-2"
#: El antecesor, nombrado y reconstruido: el contrato de registros dice que una representación nueva lo nombra y el
#: anterior se queda donde está, byte por byte (FD-RECORD-04).
ANTECESOR = dr.VERSION
ANTECESOR_DOCUMENTO = "docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md"
ANTECESOR_SHA256 = "072248c7455cf11310454ea5e30fb468d5fe905654bbc9caa97c5f2ef60d747b"

# == las fuentes de hoy ============================================================================================
MANDATO = "mandato docente del 2026-12-30 (matriz única de decisiones, reconciliada en siete clases)"
M_APARTADO_1 = f"{MANDATO}, apartado 1 (reconciliación por decisiones sucesoras trazables)"
M_CURRICULO = f"{MANDATO}, apartado del currículo (las órdenes demuestran ejecución, no comprensión causal)"
#: La decisión que de verdad resolvió las dos entradas que hoy se reclasifican. El mandato de hoy restablece su
#: dirección y, por su apartado 1, es lo que obliga a que la fila deje de leerse como abierta.
DECISION_28 = ("decisión docente del 2026-12-28 sobre lo que una orden demuestra, registrada en `TD-559` y "
               "`TD-560` (commit `23b952e3`, posterior al `f0b79cba` que escribió las dos secciones)")

#: La única cláusula de este mandato que esta capa tiene palabra por palabra.
LITERAL_LEIDO = ("No borres la historia ni mantengas artificialmente abiertas decisiones que ya fueron resueltas.",)
#: Lo que llega por el relato del encargo y no por el literal del mandato. Se declara, porque citar un literal que
#: no se leyó sería inventarlo.
LITERAL_NO_LEIDO = (
    "el enunciado exacto de las siete clases del mandato",
    "la cláusula que resuelve o encauza cada una de las seis deudas técnicas",
    "el apartado del currículo, del que el encargo relata su efecto sobre `TD-250` y `TD-531`",
)

# == las siete clases del mandato de hoy ===========================================================================
RESUELTAS = "RESUELTAS"
SUPERADAS = "SUPERADAS"
ESTE_MANDATO = "QUE_ESTE_MANDATO_RESUELVE"
DELEGADAS = "TECNICAS_DELEGADAS"
MAGNITUDES = "MAGNITUDES_PENDIENTES_DE_CALIBRACION"
REVISION_CLINICA = "REQUIEREN_REVISION_CLINICA_HUMANA"
APROBACION = "REQUIEREN_APROBACION_INSTITUCIONAL"

CLASES_DEL_MANDATO = (RESUELTAS, SUPERADAS, ESTE_MANDATO, DELEGADAS, MAGNITUDES, REVISION_CLINICA, APROBACION)

FRASE_DEL_MANDATO: dict = {
    RESUELTAS: "resueltas",
    SUPERADAS: "superadas",
    ESTE_MANDATO: "que este mandato resuelve",
    DELEGADAS: "técnicas delegadas",
    MAGNITUDES: "magnitudes pendientes de calibración",
    REVISION_CLINICA: "que requieren revisión clínica humana",
    APROBACION: "que requieren aprobación institucional",
}

# == la correspondencia, medida y no supuesta ======================================================================
EXACTA = "EQUIVALENTE_EN_ALCANCE"
PARCIAL = "PARCIAL_EL_ENUNCIADO_NO_ES_EL_MISMO"
PARTIDA = "SE_PARTE_EN_DOS_CLASES_DEL_MANDATO"
SIN_CORRESPONDENCIA = "NINGUNA_CLASE_DEL_MANDATO_LA_RECOGE"

#: Para cada clase de `DR-1`, en qué clase o clases del mandato de hoy cae, de qué tipo es la correspondencia y por
#: qué. Es lo primero que el encargo pide medir: **no es exacta**.
CORRESPONDENCIA: dict = {
    dr.RESUELTA: {
        "mandato": (RESUELTAS, ESTE_MANDATO), "tipo": PARTIDA, "anade": (ESTE_MANDATO,),
        "por_que": ("«resueltas» y «que este mandato resuelve» son dos clases del mandato y `DR-1` tenía una sola. "
                    "`DR-1` ya distinguía cuál la resolvía por el campo `fuente` y lo rendía en una vista aparte "
                    "(`cambios_de_clase`), pero no como clase: por eso ésta es la que faltaba y aquí se añade."),
    },
    dr.SUPERADA: {
        "mandato": (SUPERADAS,), "tipo": EXACTA,
        "por_que": ("el mismo alcance con el mismo significado; `DR-1` añade la causa («por evidencia posterior») y "
                    "no cambia qué entradas caen dentro."),
    },
    dr.IMPLEMENTACION: {
        "mandato": (DELEGADAS,), "tipo": PARCIAL,
        "por_que": ("no es el mismo enunciado. `DR-1` dice «el trabajo está autorizado y no requiere volver a "
                    "preguntar; lo que falta es hacerlo»; "
                    "el mandato dice que la decisión está **delegada** a la capa técnica. Medido sobre las 21 "
                    "entradas de la clase: **14** llevan su autorización en el filtro permanente del apartado 9 del "
                    "2026-12-22 —ésas sí están delegadas y no se vuelven a plantear—, **4** la llevan en una "
                    "cláusula concreta de un mandato y **3** no declaran ninguna. Las 21 caen en «técnicas "
                    "delegadas» porque ninguna espera una decisión; que siete de ellas se autorizaran por cláusula "
                    "y no por delegación es la diferencia de enunciado, y se declara en vez de borrarse."),
    },
    dr.EXPERIMENTAL: {
        "mandato": (), "tipo": SIN_CORRESPONDENCIA,
        "por_que": ("las siete clases del mandato no tienen ninguna para «autorizada para integración "
                    "experimental». Meterla en «técnicas delegadas» es defendible —nadie espera una decisión— pero "
                    "borraría la advertencia que `DR-1` protege con una prueba: UNA DECISIÓN EXPERIMENTAL NO "
                    "EQUIVALE A UNA APROBACIÓN CLÍNICA. No se elige: queda dicho y pedida la decisión."),
    },
    dr.CLINICA: {
        "mandato": (MAGNITUDES, REVISION_CLINICA), "tipo": PARTIDA,
        "anade": (MAGNITUDES, REVISION_CLINICA),
        "por_que": ("el mandato parte en dos lo que `DR-1` tenía junto: elegir una magnitud y que una persona mire "
                    "una trayectoria no son el mismo trabajo. La partición se **declara entrada por entrada** y "
                    "nunca por palabras clave, con la frase de la propia fila como fundamento; tres entradas piden "
                    "las dos cosas, de modo que las dos clases del mandato **no son disjuntas** sobre este "
                    "material."),
    },
    dr.EDUCATIVA: {
        "mandato": (), "tipo": SIN_CORRESPONDENCIA,
        "por_que": ("tampoco hay clase para «pendiente de validación educativa». «Requieren aprobación "
                    "institucional» llamaría institución a lo docente y «requieren revisión clínica humana» "
                    "llamaría clínica a una decisión de currículo o de pantalla; `DR-1` las separa a propósito. No "
                    "se elige: queda dicho y pedida la decisión."),
    },
    dr.DIFERIDA: {
        "mandato": (APROBACION,), "tipo": PARCIAL,
        "por_que": ("no es el mismo enunciado: «diferida por decisión institucional» dice que se posterga por "
                    "indicación expresa y «que requieren aprobación institucional» dice qué la desbloquearía. Las "
                    "mismas siete entradas caen en las dos, y la diferencia importa por lo que `DR-1` protege con "
                    "una prueba: diferida es diferida, **no se elimina del registro** y no detiene ninguna línea "
                    "independiente."),
    },
}


# == las seis deudas que el mandato nombra y `DR-1` no clasificaba =================================================
#: Los identificadores, tal como el encargo los nombra. No se deducen del registro de deuda —tiene 475 encabezados de
#: deuda— sino del mandato: son las seis referencias suyas que `DR-1` no cubría.
DEUDAS_DEL_MANDATO = ("TD-250", "TD-531", "TD-623", "TD-690", "TD-803", "TD-821")

#: Un encabezado de deuda, leído del registro: `#{2,4} TD-NNN · título` o `— título`, con o sin comillas invertidas.
#:
#: *[2026-12-31, `TD-1404`]* **Tres cosas que este patrón no veía**, las mismas que `TD-1400` destapó en el censo de
#: identificadores, aquí en el segundo sitio donde el mismo archivo se cuenta:
#:
#: 1. el **sufijo de letra** (`### TD-480b · ...`): el separador se exigía pegado a los dígitos;
#: 2. el encabezado **sin separador** (`### TD-602 *[2026-12-29, ...`), que el registro también escribe;
#: 3. la **cadena de sujetos** (`## TD-909 · TD-910 — ...`), donde sólo se leía el primero, de modo que `TD-885`,
#:    `TD-892`, `TD-894`, `TD-898`, `TD-907` y `TD-908` no estaban en el inventario de nadie.
#:
#: Eran **8 deudas de 599** invisibles, y el documento publicaba 591 como «las que el registro tiene hoy». La cadena
#: se lee entera sólo si termina en raya, por la misma razón que allí: `` ### TD-427 · `TD-367` no mordió `` **cita**
#: a `TD-367`, no lo declara.
_ID_DEUDA = re.compile(r"^(#{2,4})\s+`?(TD-\d+[a-z]?)`?((?:\s*·\s*`?TD-\d+[a-z]?`?)*)\s*(?:·|—|-)?\s*(.*)$")
#: Los sujetos adicionales de una cadena, cuando la cadena termina en raya.
_SUJETOS_MAS = re.compile(r"TD-\d+[a-z]?")


def inventario_de_deuda(texto: str | None = None) -> dict:
    """Las deudas que el registro de deuda tiene hoy, **leídas** y no copiadas a mano.

    Devuelve cada identificador con sus encabezados, en orden. Una deuda puede tener más de uno (`TD-690` lleva su
    «continuación»), y eso se conserva: decir que tiene uno cuando tiene dos escondería la mitad de su historia.
    """
    lineas = (DEUDA.read_text(encoding="utf-8") if texto is None else texto).splitlines()
    encontrados: dict = {}
    for numero, linea in enumerate(lineas, start=1):
        hallado = _ID_DEUDA.match(linea.strip())
        if not hallado:
            continue
        sujetos = [hallado.group(2)]
        if hallado.group(3) and linea.strip()[len(hallado.group(1)):].split(hallado.group(3))[-1].lstrip().startswith("—"):
            sujetos += _SUJETOS_MAS.findall(hallado.group(3))
        for sujeto in sujetos:
            encontrados.setdefault(sujeto, []).append({"linea": numero, "titulo": hallado.group(4),
                                                       "encabezado": hallado.group(0)})
    return {"deudas": encontrados, "cuantas": len(encontrados)}


def _d(clase: str, por_que: str, *, depende_de: tuple = (), ya_autorizado: str | None = None,
       fuente: str | None = None, residuo: str | None = None, sustituida_por: tuple = ()) -> dict:
    """Una entrada con **la misma forma** que las del antecesor, para que una sola tabla pueda sostener las dos.

    Que la forma sea la misma no se confía a la lectura: una prueba compara las claves con las que produce el
    constructor del antecesor.
    """
    return {"clase": clase, "por_que": por_que, "depende_de": tuple(depende_de),
            "ya_autorizado": ya_autorizado, "fuente": fuente, "residuo": residuo,
            "sustituida_por": tuple(sustituida_por)}


CLASIFICACION_DEUDAS: dict = {
    "TD-250": _d(dr.RESUELTA,
                 "**entra hoy a la matriz.** La pregunta —si un comportamiento puede quedar `OBSERVED` sólo por "
                 "`priority` y `action.orders`— la resolvió la decisión docente del 2026-12-28, y el apartado del "
                 "currículo de hoy restablece su dirección: una orden demuestra ejecución, **no** comprensión "
                 "causal. Está implementada y medida: seis clases de observación, cada campo sirviendo a una sola, "
                 "`curricular_behaviors.WEAK_FOR_REASONING = (\"priority\", \"action.orders\")` como los dos únicos "
                 "campos que no bastan, y la cobertura bajando de 29 a 23 de 33, con seis comportamientos pasando a "
                 "`GAP_EVIDENCE_CLASS`.",
                 fuente=DECISION_28,
                 residuo="lo que queda NO es la regla: es si esos seis huecos se cierran ligando los "
                         "comportamientos también a un campo de razonamiento o dando al encuentro una casilla donde "
                         "el residente lo exprese, y eso sigue siendo decisión docente. `R2-04·b3` no cayó en la "
                         "regla y la razón está declarada: añadir «uncertainty» al léxico sería la excepción por "
                         "desafío que la propia decisión prohíbe."),
    "TD-531": _d(dr.RESUELTA,
                 "**entra hoy a la matriz.** La contradicción entre los dos clasificadores de hueco quedó resuelta "
                 "el 2026-12-28 **sin elegir bando**: había tres derivaciones independientes de la misma "
                 "vinculación y se quitaron las de más. Hoy `curricular_behaviors` es la fuente, "
                 "`curricular_gap_kind.classify_binding` **lee** la vinculación en vez de volver a derivarla de la "
                 "frase, y un hueco declarado gobierna la clase. Medido: las tres capas dan 23, y la clasificación "
                 "pasó de «2 de vocabulario y 2 de mecanismo» a 0 y 10.",
                 fuente=DECISION_28, depende_de=("TD-250",),
                 residuo="`R1-06·b1` sigue **sin vincular** y darle una pregunta propia es decisión docente: "
                         "ninguna de las cuatro preguntas de la revisión pregunta lo que su frase describe. "
                         "`R1-06·b2` conserva su evidencia de reflexión contada aparte y sin cambiar de estado."),
    "TD-623": _d(dr.IMPLEMENTACION,
                 "**entra hoy a la matriz.** El mandato de hoy encauza la mitad que se podía encauzar: la del "
                 "desfase del censo **no es un cambio de fisiología**, que es exactamente lo que la propia deuda "
                 "midió —el banco creció a 15 casos y la línea base `BEFORE` siguió en 10—. Encauzarla no la cierra: "
                 "es trabajo con su requisito escrito.",
                 fuente=MANDATO,
                 residuo="**la otra mitad no queda resuelta**: `acs_70f_left_main` cambió de digesto "
                         "(`59be7ffcbe2c9e2c` → `77c7cae87b6f2c55`) y es el único caso del banco con reserva de "
                         "bomba 0,5. Qué enmienda posterior lo movió sigue sin explicar, y si la invariancia se "
                         "re-ancla a un árbol posterior declarado o si ese cambio es un defecto que reparar sigue "
                         "siendo **decisión docente pendiente**. `BEFORE` no se actualiza a los valores de hoy: "
                         "pondría la prueba verde borrando justo lo que protege."),
    "TD-690": _d(dr.IMPLEMENTACION,
                 "**entra hoy a la matriz.** El mandato de hoy encauza lo que queda: adaptar las guardas de la "
                 "cadena compuesta **conservando las exigencias históricas de cada etapa**, que es la condición con "
                 "la que esta deuda ya se cerró en 33 de 36 el 2026-12-29 —ninguna guarda cuyo asunto es una etapa "
                 "histórica pasó a la cadena, comprobado por los dos lados—.",
                 fuente=MANDATO,
                 residuo="quedan **3 rojas y dichas** (`TD-762`). La exención de la vista histórica es estrecha y "
                         "medida: desactivarla para todo un archivo deja 4 pruebas de la tercera enmienda sin "
                         "pasar, así que conservarla no es una comodidad."),
    "TD-803": _d(dr.IMPLEMENTACION,
                 "**entra hoy a la matriz.** El mandato de hoy encauza su criterio de retiro por la rama que no "
                 "destruye evidencia: medir el alcance y emitir **mediciones sucesoras**, sin reescribir los "
                 "`BEFORE`. Es la salida que la propia deuda nombraba primero y la que el contrato de registros "
                 "exige (FD-RECORD-04).",
                 fuente=MANDATO, depende_de=("TD-623",),
                 residuo="es **otra línea de trabajo en paralelo** quien la ejecuta: esta reconciliación la "
                         "clasifica y no la repara, y no toca `test_mechanism_matrix.py`, "
                         "`test_phase2_amendment_4_invariance.py` ni `test_runtime_shadow_evidence.py`. La relación "
                         "con `TD-623` ya está reconciliada dentro de la propia deuda: las dos lecturas son ciertas "
                         "y el alcance difiere porque midieron contra bases distintas."),
    "TD-821": _d(dr.IMPLEMENTACION,
                 "**entra hoy a la matriz.** El mandato de hoy encauza la primera de las dos salidas que la deuda "
                 "dejaba abiertas: reformular el rendimiento en **seis dimensiones** en vez de fijar un cociente "
                 "nuevo sobre un denominador de décimas de segundo. La deuda ya había medido que lo que la sombra "
                 "añade no creció —1,86 s → 1,20 s y 0,92 s → 1,01 s— y que lo que se encogió es aquello contra lo "
                 "que se comparaba.",
                 fuente=MANDATO,
                 residuo="**ningún umbral queda elegido**, y el propio `assert` dice que no hay ninguno autorizado: "
                         "reformular no es fijar el número. La prueba sigue **roja y declarada** hasta que se "
                         "reformule, y bajar el rendimiento para que el 4 vuelva a cumplirse sería reinstalar el "
                         "desperdicio. La ejecuta la línea en paralelo, no esta capa."),
}


# == lo que este mandato reclasifica ===============================================================================
#: Las entradas del registro único cuya clase cambia hoy. Cada una dice de dónde sale, adónde va, por qué, y **qué
#: decisión sucesora la resuelve** — que es lo que el encargo pide conservar. Nada se borra: la fila sigue en el
#: registro con su texto, y `DR-1` sigue publicando su clase anterior.
RECLASIFICACIONES: dict = {
    "observado_solo_por_ordenes": {
        "de": dr.EDUCATIVA, "a": dr.RESUELTA,
        "decision_sucesora": DECISION_28,
        "clausula": M_APARTADO_1,
        "por_que": ("la fila pregunta si hace falta la regla conjuntiva de `TD-250`, y `DR-1` la leía abierta "
                    "porque el apartado 8 del mandato anterior «la acota y no la elige». Pero el mismo día, y en un "
                    "commit posterior al que escribió la sección, una decisión docente **sí** la eligió y se "
                    "implementó: seis clases de observación, `WEAK_FOR_REASONING` con exactamente los dos campos "
                    "que la decisión nombra, y la cobertura repuntada de 29 a 23 con la razón escrita. Mantenerla "
                    "abierta es lo que el apartado 1 de hoy prohíbe."),
        "lo_que_sigue_abierto": ("los seis huecos de `GAP_EVIDENCE_CLASS` —si se cierran ligando un campo de "
                                 "razonamiento o dando al encuentro una casilla— siguen siendo decisión docente, y "
                                 "constan en el residuo de `TD-250`."),
    },
    "dos_clasificadores_hueco": {
        "de": dr.EDUCATIVA, "a": dr.RESUELTA,
        "decision_sucesora": DECISION_28,
        "clausula": M_APARTADO_1,
        "por_que": ("la fila dice que las dos clasificaciones «hoy conviven en el árbol» y que `test_a4` fija las "
                    "dos para que nadie elija en silencio. Medido en el árbol de hoy, ya no conviven: "
                    "`curricular_gap_kind.classify_binding` lee la vinculación y el hueco declarado gobierna la "
                    "clase, porque la resolución del 2026-12-28 quitó las dos derivaciones de más en vez de elegir "
                    "bando. La contradicción que la fila describe está **cerrada**, no abierta."),
        "lo_que_sigue_abierto": ("`R1-06·b1` sigue sin vincular y darle una pregunta propia es decisión docente; "
                                 "consta en el residuo de `TD-531`."),
    },
}

#: Entradas cuya clase **no** cambia y cuyo motivo sí: repetir en la sucesora una premisa que una medición posterior
#: dejó falsa sería exactamente lo que el apartado 1 llama mantener algo artificialmente. No es una reclasificación y
#: se cuenta aparte.
PREMISAS_SUPERADAS: dict = {
    "E-C2": {
        "clase": dr.EDUCATIVA,
        "decia": "«lo que queda es `TD-250`, la regla de combinación, medida y no adoptada»",
        "por_que_esta_superada": ("`TD-250` quedó adoptada y medida el 2026-12-28, de modo que la primera "
                                  "sub-decisión de esta fila ya no está abierta."),
        "lo_que_queda": ("la fila sigue pendiente de validación educativa por otra cosa: cómo se cierran los seis "
                         "huecos que la adopción abrió, y los cuatro huecos declarados que ya tenía. La clase no "
                         "cambia; el motivo sí."),
        "fuente": DECISION_28,
    },
    "encuadre_r1_06": {
        "clase": dr.EDUCATIVA,
        "decia": "«las dos fuentes del repositorio siguen contradiciéndose»",
        "por_que_esta_superada": ("esa contradicción es la de `TD-531` y quedó cerrada el 2026-12-28 quitando las "
                                  "derivaciones de más."),
        "lo_que_queda": ("la pregunta docente que la fila plantea de verdad —si la reevaluación que el residente ya "
                         "nombra sirve para distinguir «el paciente respondió» de «el problema se resolvió»— sigue "
                         "abierta. La clase no cambia; el motivo sí."),
        "fuente": DECISION_28,
    },
}


# == el eje del mandato, declarado donde la correspondencia se parte ===============================================
AMBAS_CLINICAS = (MAGNITUDES, REVISION_CLINICA)

#: La partición de la clase clínica, **entrada por entrada**, con la frase de la propia fila como fundamento. No se
#: deriva de palabras clave: una regla léxica sobre 35 filas elegiría en silencio, que es lo que `CLAUDE.md` prohíbe.
EJE_CLINICO: dict = {
    "C-D9": (MAGNITUDES, "«bajar la rodilla de la congestión por precarga es elegir una magnitud fisiológica»"),
    "C-D10": (REVISION_CLINICA, "«es decisión clínica **y** de arquitectura del núcleo: exigiría una enmienda»; no "
                                "nombra ninguna magnitud que elegir"),
    "C-D11": (MAGNITUDES, "«las dos magnitudes de la regla del colapso son dos umbrales fisiológicos»"),
    "C-D15": (MAGNITUDES, "la fila elige entre dos retenciones medidas —5,000 % y 3,516 %—: es un parámetro, no un "
                          "juicio sobre una trayectoria"),
    "C-D17": (MAGNITUDES, "la fila pregunta si la fracción residual tras la hemostasia debe permitir una "
                          "estabilización verdadera: la fracción es la magnitud"),
    "C-D19": (MAGNITUDES, "la fila pide el punto de la conducción por potasio, dicho en dos potasios y no en "
                          "milivoltios por milimol: es un punto"),
    "C-D21": (REVISION_CLINICA, "distinguir dos causas farmacológicas que escriben el mismo campo y decidir si el "
                                "glucagón recibe canal propio es arquitectura y juicio, no una cifra"),
    "C-D23": (MAGNITUDES, "«el límite inferior de autorregulación», que el candidato declara débilmente "
                          "identificado"),
    "C-D24": (MAGNITUDES, "«el punto DENTRO de la banda de entrega de llegada de GI»"),
    "C-D25": (AMBAS_CLINICAS, "pide dos cosas a la vez: el **tramo** del límite —una magnitud— y **si el límite se "
                              "lee por paciente**, que es una decisión de modelado que nadie puede medir"),
    "C-D26": (AMBAS_CLINICAS, "«qué compra la atropina» es juicio clínico, y la única magnitud del módulo —los 18 "
                              "latidos— no tiene fundamento fuera del bloqueo nodal para el que se decidió"),
    "C-D27": (MAGNITUDES, "la fila pide el reparto de cada causa farmacológica entre las dos primitivas del eje "
                          "cronotrópico: un reparto es una magnitud"),
    "C-D29": (AMBAS_CLINICAS, "pide dos cosas a la vez, y la propia fila las separa: (a) declarar la ganancia de "
                              "distrés a pulsión es una **magnitud** —fija cuántos /min de pulsión produce un grado "
                              "de distrés, y de ahí sale toda la PaCO₂ de la familia— y (b) declarar que el mapeo "
                              "certificado **no** cubre la PaCO₂ de llegada del asma es un **juicio clínico** sobre "
                              "una limitación, no un número"),
    "C-D31": (REVISION_CLINICA, "clasificar los 33 módulos en fisiología de la enfermedad, mecanismo común y "
                                "presentación es exactamente la frontera que el mandato reserva, y **no** hay "
                                "ninguna magnitud que calibrar en ella: no entra en las magnitudes pendientes "
                                "porque no hay ningún número que elegir, sólo una frontera que juzgar"),
    # *[2026-12-31, `TD-1100`: las tres filas de la rama `phase-14-next-family`.]*
    "C-D32": (MAGNITUDES, "«dónde se sienta un arribo hipovolémico de trauma en la curva de precarga»: la región "
                          "está declarada con tres testigos y **ninguno elegido**, y el efecto de elegir está "
                          "medido en unos 95 mmHg al minuto 4; elegir el testigo es elegir un punto"),
    "C-D33": (AMBAS_CLINICAS, "pide dos cosas a la vez, y la propia fila las separa: (a) un escritor de agua "
                              "pulmonar exige una **magnitud** que nadie ha fundamentado —la velocidad de "
                              "reexpansión— y (b) declarar que el mapeo cubre la pérdida y **no** la compresión es "
                              "un **juicio clínico** sobre una limitación, no un número"),
    "C-D34": (REVISION_CLINICA, "que el núcleo detenga un arribo de trauma sin tratar **es la enfermedad**, y lo "
                                "que la fila pide es juzgarlo: declarar la regla de colapso elegiría las dos `TBD` "
                                "del propio mensaje —umbral y permanencia— y **no se recomienda**, así que lo que "
                                "queda es un juicio sobre una limitación y, aparte, una decisión arquitectónica "
                                "sobre el sondeo, que no es una magnitud"),
    "C-D35": (REVISION_CLINICA, "la elección provisional está medida; queda la revisión humana de los tres puntos."),
    "C-D37": (AMBAS_CLINICAS, "para declarar volumen individual haría falta una magnitud; para reconocer la limitación de familia hace falta revisión humana."),
    "C-L1": (REVISION_CLINICA, "las tres limitaciones están declaradas y lo que falta es que alguien las juzgue; "
                               "`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta"),
    "F-1b": (MAGNITUDES, "«exige decidir contra qué PO2 de extremo capilar se mide una extracción máxima»"),
    "F-1c": (REVISION_CLINICA, "«fija el **orden** de dos decisiones clínicas y no su contenido»: un orden no es una "
                               "magnitud"),
    "F-4": (MAGNITUDES, "«es, una por una, calibración clínica: no hay ancla publicada por señal»"),
    "F-5": (REVISION_CLINICA, "«decidir si la perfusión regional merece ser una cantidad aparte» es una pregunta de "
                              "si, no de cuánto"),
    "GI-D1": (MAGNITUDES, "«exige un ancla clínica de g/dL por hora de hemorragia no controlada»"),
    "GI-D2": (MAGNITUDES, "«la ganancia por unidad de glóbulos la fija el mismo ancla»"),
    "GI-D4": (MAGNITUDES, "«exige un ancla de mmol/L por hora de hipoperfusión»"),
    "M-3": (REVISION_CLINICA, "«qué motor acierta en el relleno bajo transfusión es juicio clínico»"),
    "M-5": (REVISION_CLINICA, "«es una decisión de modelado» con la limitación ya declarada dentro del registro"),
    "M-6": (MAGNITUDES, "«encender el reclutamiento y elegir una tasa son dos magnitudes»"),
    "S-1": (REVISION_CLINICA, "«decide si una fiebre cuesta algo»: una pregunta de si, y además del núcleo"),
    "S-3": (MAGNITUDES, "«exige una magnitud que nadie ha escrito, con su región y su revisión»"),
    "U-4": (REVISION_CLINICA, "«escribir frases clínicas nuevas para una familia es juicio clínico sobre lo "
                              "escrito»"),
    "U-9": (REVISION_CLINICA, "la fila dice que qué cuenta como nombrar un antecedente es juicio clínico"),
    "aclaramiento_lactato": (MAGNITUDES, "«desarrollar está autorizado, decidir la constante no»: la constante es "
                                         "la magnitud"),
    "canales_consciencia": (REVISION_CLINICA, "«cuántos canales hay es la pregunta»: elegir los canales es "
                                              "arquitectura clínica, no una cifra"),
    "cerebro_mal_perfundido": (AMBAS_CLINICAS, "«exigen elegir una magnitud fisiológica o escribir dentro del "
                                               "núcleo certificado»: la propia fila pone las dos"),
    "colico_renal": (REVISION_CLINICA, "«qué pasa cuando se descomprime la vía urinaria es una decisión clínica; "
                                       "construirlo sin ella sería inventarla»"),
    "lactato_reversible": (MAGNITUDES, "la región está medida y «no hay ningún punto elegido»"),
    "magnitudes_tres_familias": (REVISION_CLINICA, "dónde vive un parámetro —dentro del digesto certificado o "
                                                   "fuera— es una decisión de alcance, no una magnitud"),
    "regla_colapso": (REVISION_CLINICA, "«cuatro alternativas medidas y ninguna elegida»: elegir entre conductas, "
                                        "no fijar un número; las dos magnitudes de esa regla son `C-D11`"),
    "residual_toracico": (REVISION_CLINICA, "«es juicio clínico sobre el residual de 0,55 que el motor heredado "
                                            "declara»"),
}

#: Las entradas cuyo eje del mandato NO sale de su clase: las cuatro deudas que el mandato encauza hoy caen a la vez
#: en «que este mandato resuelve» y en «técnicas delegadas», porque el mandato da la dirección y la ejecución queda
#: delegada. Que las dos clases del mandato se solapen es un resultado, no un atajo.
EJE_DECLARADO: dict = {
    "TD-623": ((ESTE_MANDATO, DELEGADAS), "el mandato de hoy da la dirección de la mitad del censo y la ejecución "
                                          "queda delegada"),
    "TD-690": ((ESTE_MANDATO, DELEGADAS), "el mandato de hoy da la condición —conservar las exigencias históricas— "
                                          "y la ejecución queda delegada"),
    "TD-803": ((ESTE_MANDATO, DELEGADAS), "el mandato de hoy elige la rama de las mediciones sucesoras y la "
                                          "ejecución queda delegada"),
    "TD-821": ((ESTE_MANDATO, DELEGADAS), "el mandato de hoy elige reformular en seis dimensiones y la ejecución "
                                          "queda delegada"),
}

#: `C-D20` lleva fecha de hoy y **no** es de este mandato: la resolvió «las cinco direcciones clínicas del
#: 2026-12-30», una decisión distinta del mismo día. Se declara en vez de deducirse de la fecha.
EJE_DECLARADO["C-D20"] = ((RESUELTAS,), "la resolvieron las cinco direcciones clínicas del 2026-12-30, que son una "
                                        "decisión distinta de este mandato aunque lleven la misma fecha")


# == la lectura ====================================================================================================
def clasificacion_sucesora() -> dict:
    """Las entradas del antecesor con las reclasificaciones de hoy aplicadas, más las seis deudas.

    Una reclasificación **no borra** la fila: cambia su clase y su motivo, y nombra la decisión sucesora en el campo
    `fuente`. La clase anterior sigue publicada en el antecesor y además consta en `RECLASIFICACIONES`.
    """
    salida = dict(dr.clasificacion())
    for clave, cambio in RECLASIFICACIONES.items():
        salida[clave] = {**salida[clave], "clase": cambio["a"], "por_que": cambio["por_que"],
                         "fuente": cambio["decision_sucesora"], "residuo": cambio["lo_que_sigue_abierto"]}
    salida.update(CLASIFICACION_DEUDAS)
    return salida


def eje_del_mandato() -> dict:
    """Para cada entrada, en qué clase o clases del mandato de hoy cae, con su fundamento y de dónde sale.

    Sale de tres sitios y de ninguno más: de `EJE_DECLARADO` cuando la entrada lo declara, de `EJE_CLINICO` cuando la
    clase clínica se parte, y de `CORRESPONDENCIA` cuando la clase de `DR-1` basta. Una entrada cuya clase no tiene
    ninguna clase del mandato queda con la tupla **vacía**, que es el resultado y no un hueco del código.
    """
    salida: dict = {}
    for clave, dato in clasificacion_sucesora().items():
        if clave in EJE_DECLARADO:
            clases, fundamento = EJE_DECLARADO[clave]
            salida[clave] = {"clases": tuple(clases), "fundamento": fundamento, "origen": "declarado"}
            continue
        if clave in EJE_CLINICO:
            clases, fundamento = EJE_CLINICO[clave]
            clases = clases if isinstance(clases, tuple) else (clases,)
            salida[clave] = {"clases": tuple(clases), "fundamento": fundamento, "origen": "particion_clinica"}
            continue
        regla = CORRESPONDENCIA[dato["clase"]]
        if regla["tipo"] != PARTIDA:
            salida[clave] = {"clases": tuple(regla["mandato"]), "fundamento": regla["por_que"],
                             "origen": "de_la_clase"}
            continue
        if dato["clase"] == dr.RESUELTA:
            # La única mitad que se puede derivar sin declarar nada: lo resuelve ESTE mandato si su propio campo
            # `fuente` lo nombra. Ninguna entrada del antecesor lo nombra, porque es posterior a él.
            de_hoy = MANDATO in str(dato["fuente"] or "")
            salida[clave] = {"clases": (ESTE_MANDATO,) if de_hoy else (RESUELTAS,),
                             "fundamento": ("su campo `fuente` nombra este mandato" if de_hoy else
                                            "su campo `fuente` nombra una decisión anterior a este mandato"),
                             "origen": "del_campo_fuente"}
            continue
        # La otra partida -- la clínica -- no se deriva: se declara. Una entrada sin declarar deja la tupla vacía y
        # `reconciliacion_sucesora` la reporta, en vez de caer en una de las dos clases por descarte.
        salida[clave] = {"clases": (), "fundamento": "la partición clínica de esta entrada no está declarada",
                         "origen": "sin_declarar"}
    return salida


def _clases_que_se_anaden() -> set:
    """Las clases del mandato que el antecesor NO tenía como clase, y que esta sucesora **añade**.

    Las declara cada correspondencia partida, en su campo `anade`, porque de una clase que se parte en dos sólo una
    mitad es nueva a veces y las dos otras veces, y eso no se deduce del tipo: de `RESUELTA_EXPLICITAMENTE` sale
    «resueltas», que el antecesor ya nombraba, y «que este mandato resuelve», que no; de «pendiente de validación
    clínica» salen dos que el antecesor no nombraba ninguna. `TECNICAS_DELEGADAS` y
    `REQUIEREN_APROBACION_INSTITUCIONAL` no se añaden: existían con otro enunciado, y esa diferencia es `PARCIAL`.
    """
    return {clase for dato in CORRESPONDENCIA.values() for clase in dato.get("anade", ())}


def correspondencia() -> dict:
    """Si las siete clases del antecesor y las siete del mandato de hoy se corresponden. **Medido: no es exacta.**"""
    eje = eje_del_mandato()
    declarado = clasificacion_sucesora()
    por_clase_del_mandato: dict = {clase: [] for clase in CLASES_DEL_MANDATO}
    sin_clase: list = []
    for clave, dato in eje.items():
        if not dato["clases"]:
            sin_clase.append(clave)
        for clase in dato["clases"]:
            por_clase_del_mandato[clase].append(clave)
    tipos = {clase: CORRESPONDENCIA[clase]["tipo"] for clase in dr.CLASES}
    con_dos = sorted(clave for clave, dato in eje.items() if len(dato["clases"]) > 1)
    return {
        "exacta": all(tipo == EXACTA for tipo in tipos.values()),
        "tipos": tipos,
        "exactas": sorted(clase for clase, tipo in tipos.items() if tipo == EXACTA),
        "parciales": sorted(clase for clase, tipo in tipos.items() if tipo == PARCIAL),
        "partidas": sorted(clase for clase, tipo in tipos.items() if tipo == PARTIDA),
        "sin_correspondencia": sorted(clase for clase, tipo in tipos.items() if tipo == SIN_CORRESPONDENCIA),
        "por_clase_del_mandato": {clase: sorted(claves) for clase, claves in por_clase_del_mandato.items()},
        "conteo_del_mandato": {clase: len(claves) for clase, claves in por_clase_del_mandato.items()},
        "entradas_sin_clase_del_mandato": sorted(sin_clase),
        "entradas_en_dos_clases_del_mandato": con_dos,
        "clases_del_mandato_que_se_anaden": sorted(_clases_que_se_anaden()),
        "clases_del_mandato_que_ya_existian_con_otro_nombre": sorted(
            clase for dato in CORRESPONDENCIA.values() if dato["tipo"] == PARCIAL for clase in dato["mandato"]),
        "total": len(declarado),
    }


def reconciliacion_sucesora(texto: str | None = None, texto_deuda: str | None = None) -> dict:
    """El cruce entre lo que los DOS registros tienen y lo que esta capa clasifica. **Falla cerrado por omisión.**

    Tres formas de quedar incompleta, y las tres ponen su prueba roja: una entrada del registro único que nadie
    clasifica (la que el antecesor ya vigilaba), una deuda declarada cuyo encabezado el registro de deuda no tiene, y
    una deuda clasificada que no está entre las que el mandato nombra.
    """
    antecesor = dr.reconciliacion(texto)
    inventario = inventario_de_deuda(texto_deuda)
    declarado = clasificacion_sucesora()
    deudas_declaradas = sorted(CLASIFICACION_DEUDAS)
    deudas_ausentes = [clave for clave in deudas_declaradas if clave not in inventario["deudas"]]
    deudas_fuera_del_mandato = [clave for clave in deudas_declaradas if clave not in DEUDAS_DEL_MANDATO]
    deudas_del_mandato_sin_clasificar = [clave for clave in DEUDAS_DEL_MANDATO if clave not in CLASIFICACION_DEUDAS]
    reclasificadas_desconocidas = [clave for clave in RECLASIFICACIONES if clave not in dr.clasificacion()]
    premisas_desconocidas = [clave for clave in PREMISAS_SUPERADAS if clave not in dr.clasificacion()]
    eje = eje_del_mandato()
    particion_sin_declarar = [clave for clave, dato in eje.items() if dato["origen"] == "sin_declarar"]
    particion_sobrante = [clave for clave in EJE_CLINICO
                          if declarado.get(clave, {}).get("clase") != dr.CLINICA]
    por_clase: dict = {clase: [] for clase in dr.CLASES}
    for clave, dato in declarado.items():
        por_clase[dato["clase"]].append(clave)
    return {
        "version": VERSION, "antecesor": ANTECESOR,
        "entradas_del_registro_unico": antecesor["entradas_del_registro"],
        "deudas_clasificadas": len(CLASIFICACION_DEUDAS),
        "entradas": len(declarado),
        "deudas_en_el_registro_de_deuda": inventario["cuantas"],
        "sin_clasificar": antecesor["sin_clasificar"],
        "sobrantes": antecesor["sobrantes"],
        "deudas_ausentes": sorted(deudas_ausentes),
        "deudas_fuera_del_mandato": sorted(deudas_fuera_del_mandato),
        "deudas_del_mandato_sin_clasificar": sorted(deudas_del_mandato_sin_clasificar),
        "reclasificadas_desconocidas": sorted(reclasificadas_desconocidas),
        "premisas_desconocidas": sorted(premisas_desconocidas),
        "particion_clinica_sin_declarar": sorted(particion_sin_declarar),
        "particion_clinica_sobrante": sorted(particion_sobrante),
        "por_clase": {clase: sorted(claves) for clase, claves in por_clase.items()},
        "conteo": {clase: len(claves) for clase, claves in por_clase.items()},
        "conteo_del_antecesor": dict(antecesor["conteo"]),
        "reclasificadas": {clave: {"de": dato["de"], "a": dato["a"]}
                           for clave, dato in sorted(RECLASIFICACIONES.items())},
        "premisas_superadas": sorted(PREMISAS_SUPERADAS),
        "nada_se_borra": ("Ninguna entrada se retira de ninguno de los dos registros, y ninguna fila histórica se "
                          "reescribe. Una entrada que cambia de clase conserva su fila y su clase anterior sigue "
                          "publicada en el antecesor."),
    }


def antecesor_reconstruido() -> dict:
    """El antecesor, reconstruido desde su propio generador y comprobado contra los bytes publicados."""
    texto = dr.render()
    publicado = (RAIZ / ANTECESOR_DOCUMENTO).read_bytes()
    return {"version": ANTECESOR, "documento": ANTECESOR_DOCUMENTO,
            "sha256_declarado": ANTECESOR_SHA256,
            "sha256_publicado": hashlib.sha256(publicado).hexdigest(),
            "sha256_regenerado": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
            "bytes": len(publicado),
            "reconstruye": texto.encode("utf-8") == publicado}


# == la contradicción CLÍNICA que aparece al reconciliar, y que esta capa NO resuelve ==============================
#: El mandato autoriza reconciliar lo técnico. Esta contradicción es **clínica**, así que se declara con la pregunta
#: formulada y sin tocar la clase de ninguna de las dos entradas: `C-D9` y `C-D10` siguen exactamente donde el
#: antecesor las dejó. `CLAUDE.md`: señalar la contradicción y pedir decisión, sin elegir en silencio.
CONTRADICCION_CLINICA = "C-D9 / C-D10 · el paciente de la congestión por precarga"
CONTRADICCIONES_CLINICAS: dict = {
    CONTRADICCION_CLINICA: {
        "que_es": ("La fila `C-D9` del registro único pide bajar la rodilla de la congestión por precarga sobre un "
                   "paciente concreto, y lo describe así: «**único** de los diez casos anclables cuya reserva de "
                   "bomba no es plena (0,5; los otros nueve, 1,0)», con la consecuencia clínica de que «hoy un "
                   "residente puede sobrecargar de volumen a esta paciente y no ver ninguna consecuencia». "
                   "`docs/PHASE5_SEVENTH_FAMILY.md` lleva desde el 2026-12-29 una corrección que dice que ese "
                   "motivo quedó **falso**: tras la reparación de `TD-597` el adaptador lee el arribo del banco, "
                   "«el acoplamiento de congestión por precarga **no alcanza a un paciente: alcanza a cero**», y "
                   "ninguno de los 15 pacientes con adaptador declara reserva reducida."),
        "fuentes": {
            "docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md": (
                "la fila `C-D9`, escrita en el ciclo de la séptima familia: el paciente existe, su reserva es 0,5 y "
                "la recomendación (a) —bajar la rodilla— se pide **antes** de cualquier promoción."),
            "docs/PHASE5_SEVENTH_FAMILY.md": (
                "la corrección del 2026-12-29, que conserva las cifras originales sin reescribirlas y declara que "
                "la frase «el único con reserva de bomba 0,5» **no describe el estado actual**; deja abierta a "
                "decisión docente una pregunta anterior: si algún caso del banco **debe** declarar una reserva de "
                "bomba reducida."),
        },
        "medido_aqui": ("sin tocar nada y sin juzgar fisiología: `clinical_cases.py` no menciona `pump_reserve` "
                        "**ni una vez**, de modo que el banco no declara reserva reducida en ningún caso; el 0,5 "
                        "está en `clinical_core/acs_reference.py` como el punto medio de una banda `FAMILY_CANDIDATE` "
                        "(0,3–0,7) de la referencia fija de la Fase 2, no como el dato de una paciente. La premisa "
                        "sigue además viva en una tercera fuente, `test_concurrent_mechanisms_analysis.py`, que "
                        "describe el 0,5 como «la del único caso del banco que la declara»."),
        "clase_que_conserva": dr.CLINICA,
        "elegida": None,
        "por_que_no_se_elige": ("Las tres salidas son clínicas y ninguna es técnica. Si la paciente ya no existe "
                                "como tal, la alternativa (d) de la propia fila —declarar que la congestión por "
                                "precarga no es observable en el banco— pasa de ser la peor a ser la que describe "
                                "el árbol, y bajar la rodilla dejaría de tener sobre quién medirse. Si en cambio "
                                "algún caso **debe** declarar reserva reducida, eso es fisiología de llegada y es "
                                "una decisión clínica anterior, no una consecuencia de ésta. Elegir aquí sería "
                                "exactamente lo que el encargo prohíbe: el mandato autoriza reconciliar lo técnico, "
                                "no lo clínico."),
        "pregunta": ("¿`C-D9` sigue teniendo paciente? Y si no lo tiene: ¿la pregunta que va delante es si algún "
                     "caso del banco debe declarar una reserva de bomba reducida —y cuál—, antes de cualquier "
                     "rodilla? `C-D10` depende de `C-D9` y viaja con la respuesta."),
        "lo_que_no_se_hace": ("`C-D9` y `C-D10` conservan su clase `PENDIENTE_DE_VALIDACION_CLINICA` y su texto. No "
                              "se reclasifican como superadas: una premisa superada por medición no dice qué pasa "
                              "con la pregunta clínica que la fila plantea."),
        "relacion": ("es el mismo cambio que dejó atrás las dos mediciones de `TD-803`: la reparación de `TD-597` "
                     "en `1e74fed4`. Por ahí entra esta contradicción en esta reconciliación y no en otra."),
    },
}


# == el documento ==================================================================================================
def _nombre(clave: str) -> str:
    titulo = dr.SECCIONES.get(clave)
    return f"`{clave}`" if titulo is None else f"«{titulo}»"


def _fila(clave: str, dato: Mapping, eje: Mapping) -> str:
    depende = ", ".join(f"`{item}`" for item in dato["depende_de"]) or "—"
    sustituye = ", ".join(f"`{item}`" for item in dato["sustituida_por"])
    extra = f" Sustituida por {sustituye}." if sustituye else ""
    autorizado = f" **Autorización ya concedida:** {dato['ya_autorizado']}." if dato["ya_autorizado"] else ""
    residuo = f" **Lo que su clase no cubre:** {dato['residuo']}" if dato["residuo"] else ""
    clases = ", ".join(f"`{clase}`" for clase in eje["clases"]) or "**ninguna de las siete del mandato**"
    return (f"| {_nombre(clave)} | `{dato['clase']}` | {clases} | {dato['por_que']}{extra}{autorizado}{residuo} "
            f"| {depende} |")


def render_sucesor() -> str:
    """El documento de la reconciliación sucesora, generado. Se compara byte a byte con su generador."""
    informe = reconciliacion_sucesora()
    corr = correspondencia()
    eje = eje_del_mandato()
    declarado = clasificacion_sucesora()
    inventario = inventario_de_deuda()
    salida: list = []
    w = salida.append
    w("# Reconciliación sucesora: los dos registros en una sola matriz")
    w("")
    w("**Generado.** Este archivo lo produce `test_decision_reconciliation_successor_analysis.render_sucesor` y se")
    w("compara byte a byte con su generador: no se edita a mano. Apartado 1 del mandato del 2026-12-30.")
    w("")
    w(f"**Registro sucesor.** Su antecesor es `{ANTECESOR}`, publicado en `{ANTECESOR_DOCUMENTO}`, SHA-256")
    w(f"`{ANTECESOR_SHA256}`. Ese documento **no se reescribe**: un registro generado es inmutable y una")
    w("representación nueva es un sucesor que lo nombra (FD-RECORD-01 a FD-RECORD-04). El antecesor se reconstruye")
    w("desde su propio generador en cada verificación, y una prueba lo comprueba contra ese digesto.")
    w("")
    w("**Qué añade sobre el antecesor.** Cuatro cosas: cubre las **seis deudas técnicas** que el mandato nombra y")
    w("que vivían sólo en el registro de deuda; **reclasifica** lo que ya estaba resuelto y seguía leyéndose")
    w("abierto, nombrando la decisión sucesora; **mide** la correspondencia entre las siete clases del antecesor y")
    w("las siete de este mandato, y añade las que faltaban; y **declara las premisas superadas** de dos entradas")
    w("cuya clase no cambia. Al hacerlo apareció una **contradicción clínica** entre dos documentos: queda")
    w("señalada, con su pregunta formulada y **sin resolver**, porque reconciliar lo técnico no autoriza decidir lo")
    w("clínico.")
    w("")
    w("**Qué no es.** No es una decisión, no concede nada, no resuelve ninguna contradicción clínica, no repara")
    w("ninguna deuda, no mueve una entrada de un registro al otro, no crea un tercer registro, no toca fisiología,")
    w("autoridad, el lector, `clinical_core/`, `validation/`, los baselines ni ningún registro sellado, y no usa IA.")
    w("")
    w("## El inventario, leído de los dos registros")
    w("")
    w(f"- entradas del registro único (`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`): "
      f"**{informe['entradas_del_registro_unico']}**, todas clasificadas por el antecesor")
    w(f"- deudas que el mandato nombra y el antecesor no clasificaba: **{informe['deudas_clasificadas']}** "
      f"(`{'`, `'.join(DEUDAS_DEL_MANDATO)}`)")
    w(f"- **total de esta matriz: {informe['entradas']}**")
    w(f"- encabezados de deuda que el registro de deuda tiene hoy: {informe['deudas_en_el_registro_de_deuda']}; esta")
    w("  matriz clasifica sólo los que el mandato nombra, y no duplica el contenido de ninguno")
    w("")
    w("Los encabezados de las seis se **leen** del registro de deuda, no se copian: si uno se renombra o")
    w("desaparece, esta reconciliación falla cerrado. Lo que cada una dice sigue en su registro; aquí está su clase.")
    w("")
    w("| Deuda | Encabezado, tal como el registro lo tiene | Línea |")
    w("|---|---|---|")
    for clave in DEUDAS_DEL_MANDATO:
        for encabezado in inventario["deudas"][clave]:
            w(f"| `{clave}` | {encabezado['titulo']} | {encabezado['linea']} |")
    w("")
    w("## La correspondencia entre las siete clases del antecesor y las siete del mandato")
    w("")
    w("Lo primero que el mandato pide medir, y el resultado es que **no es exacta**: de las siete clases del")
    w("antecesor, **una** equivale en alcance a una del mandato, **dos** se parten en dos, **dos** se corresponden")
    w("con otro enunciado y **dos no tienen ninguna clase del mandato donde caer**.")
    w("")
    w("| Clase del antecesor | Clase o clases del mandato | Correspondencia | Por qué |")
    w("|---|---|---|---|")
    for clase in dr.CLASES:
        regla = CORRESPONDENCIA[clase]
        destino = ", ".join(f"`{item}`" for item in regla["mandato"]) or "— ninguna —"
        w(f"| `{clase}` | {destino} | `{regla['tipo']}` | {regla['por_que']} |")
    w("")
    w("**Las clases que esta sucesora añade**, porque el antecesor no podía nombrarlas: "
      + ", ".join(f"`{clase}`" for clase in corr["clases_del_mandato_que_se_anaden"]) + ". Las dos restantes —"
      + ", ".join(f"`{clase}`" for clase in corr["clases_del_mandato_que_ya_existian_con_otro_nombre"])
      + "— ya existían con otro enunciado, y la diferencia se declara en vez de borrarse.")
    w("")
    w("**Las clases antiguas siguen siendo las del antecesor.** Esta capa no las sustituye: añade un eje. Cada")
    w("entrada conserva su clase de `DR-1` y lleva además la del mandato, de modo que los conteos del antecesor se")
    w("reconstruyen sin interpretación.")
    w("")
    w("## Cuántas entradas en cada clase")
    w("")
    w("| Clase del antecesor | En el antecesor | En esta sucesora |")
    w("|---|---:|---:|")
    for clase in dr.CLASES:
        w(f"| `{clase}` | {informe['conteo_del_antecesor'][clase]} | {informe['conteo'][clase]} |")
    w(f"| **total** | **{informe['entradas_del_registro_unico']}** | **{informe['entradas']}** |")
    w("")
    w("| Clase del mandato | Entradas |")
    w("|---|---:|")
    for clase in CLASES_DEL_MANDATO:
        w(f"| `{clase}` ({FRASE_DEL_MANDATO[clase]}) | {corr['conteo_del_mandato'][clase]} |")
    w("")
    w(f"Las cifras del eje del mandato suman {sum(corr['conteo_del_mandato'].values())} sobre "
      f"{informe['entradas'] - len(corr['entradas_sin_clase_del_mandato'])} entradas, porque "
      f"**{len(corr['entradas_en_dos_clases_del_mandato'])}** caen en dos clases suyas a la vez: "
      + ", ".join(_nombre(clave) for clave in corr["entradas_en_dos_clases_del_mandato"]) + ". Las clases del")
    w("mandato **no son disjuntas** sobre este material, y eso es un resultado medido.")
    w("")
    w(f"**Lo que las siete del mandato no recogen: {len(corr['entradas_sin_clase_del_mandato'])} entradas.** Son")
    w("las de `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` y `PENDIENTE_DE_VALIDACION_EDUCATIVA`. No se fuerzan:")
    w("meterlas en la clase más parecida borraría lo que el antecesor protege con una prueba —que una decisión")
    w("experimental no equivale a una aprobación clínica, y que lo docente no es lo institucional—. **Queda dicho y")
    w("pedida la decisión.**")
    w("")
    w("## Lo que este mandato reclasifica, con su decisión sucesora")
    w("")
    w("El apartado 1 prohíbe mantener artificialmente abiertas decisiones ya resueltas. Éstas lo estaban:")
    w("")
    w("| Entrada | Clase en el antecesor | Clase en la sucesora | Decisión sucesora que la resuelve | Cláusula |")
    w("|---|---|---|---|---|")
    for clave, cambio in sorted(RECLASIFICACIONES.items()):
        w(f"| {_nombre(clave)} | `{cambio['de']}` | `{cambio['a']}` | {cambio['decision_sucesora']} | "
          f"{cambio['clausula']} |")
    w("")
    for clave, cambio in sorted(RECLASIFICACIONES.items()):
        w(f"**{_nombre(clave)}.** {cambio['por_que']}")
        w("")
        w(f"*Lo que sigue abierto:* {cambio['lo_que_sigue_abierto']}")
        w("")
    w("**Nada se borra.** La fila sigue en el registro único con su texto, el antecesor sigue publicando su clase")
    w("anterior, y ninguna entrada se mueve de un registro al otro.")
    w("")
    w("## Premisas superadas, sin cambio de clase")
    w("")
    w("Dos entradas siguen en su clase y su motivo ya no es cierto. Repetirlo aquí sería mantener algo")
    w("artificialmente, así que se declara y la clase no se toca.")
    w("")
    w("| Entrada | Clase | Lo que su motivo decía | Por qué está superada | Lo que de verdad queda |")
    w("|---|---|---|---|---|")
    for clave, dato in sorted(PREMISAS_SUPERADAS.items()):
        w(f"| {_nombre(clave)} | `{dato['clase']}` | {dato['decia']} | {dato['por_que_esta_superada']} | "
          f"{dato['lo_que_queda']} |")
    w("")
    w("## La matriz, entrada por entrada")
    w("")
    for clase in dr.CLASES:
        claves = informe["por_clase"][clase]
        if not claves:
            continue
        w(f"### {dr.SIGNIFICADO[clase]['frase'].capitalize()} — `{clase}` ({len(claves)})")
        w("")
        w("| Entrada | Clase del antecesor | Clase del mandato | Por qué, y qué deja fuera | Depende de |")
        w("|---|---|---|---|---|")
        for clave in claves:
            w(_fila(clave, declarado[clave], eje[clave]))
        w("")
    w("## La partición clínica, declarada entrada por entrada")
    w("")
    w("El mandato parte en dos lo que el antecesor tenía junto. La partición **no se deriva de palabras clave**: una")
    w("regla léxica sobre 35 filas elegiría en silencio. Cada fila la declara, con la frase de la propia entrada")
    w("como fundamento.")
    w("")
    w("| Entrada | Clase o clases del mandato | Fundamento, de la propia fila |")
    w("|---|---|---|")
    for clave in sorted(EJE_CLINICO):
        clases, fundamento = EJE_CLINICO[clave]
        clases = clases if isinstance(clases, tuple) else (clases,)
        w(f"| {_nombre(clave)} | {', '.join(f'`{item}`' for item in clases)} | {fundamento} |")
    w("")
    w("## Lo que no se leyó, dicho donde importa")
    w("")
    w("De este mandato esta capa tiene **una** cláusula palabra por palabra, la del apartado 1:")
    w("")
    for literal in LITERAL_LEIDO:
        w(f"> «{literal}»")
        w("")
    w("Lo demás llega por el encargo que lo relata, y se declara en vez de citarse como si se hubiera leído:")
    w("")
    for item in LITERAL_NO_LEIDO:
        w(f"- {item}")
    w("")
    w("Por eso ninguna entrada de esta sucesora cita una frase del mandato que no esté arriba, y una prueba lo")
    w("comprueba.")
    w("")
    w("## La contradicción **clínica** que aparece al reconciliar, y que esta capa no resuelve")
    w("")
    w("El mandato autoriza reconciliar lo técnico. Ésta es clínica, así que queda **señalada, con la pregunta")
    w("formulada y sin elegir**, y las entradas que toca conservan su clase y su texto.")
    w("")
    for clave, dato in CONTRADICCIONES_CLINICAS.items():
        w(f"### {clave}")
        w("")
        w(f"**Qué es.** {dato['que_es']}")
        w("")
        w("| Fuente | Qué dice |")
        w("|---|---|")
        for fuente, dice in dato["fuentes"].items():
            w(f"| `{fuente}` | {dice} |")
        w("")
        w(f"**Lo que esta reconciliación midió.** {dato['medido_aqui']}")
        w("")
        w(f"**Por qué no se elige.** {dato['por_que_no_se_elige']}")
        w("")
        w(f"**La pregunta, formulada.** {dato['pregunta']}")
        w("")
        w(f"**Lo que no se hace.** {dato['lo_que_no_se_hace']}")
        w("")
        w(f"**Por dónde entra aquí.** {dato['relacion']}")
        w("")
    w("## La contradicción técnica del antecesor, que sigue sin resolverse")
    w("")
    w(f"`{dr.CONTRADICCION}` sigue **sin elegir**, exactamente como el antecesor la dejó, con sus dos clases")
    w("candidatas y ninguna escogida. Esta sucesora no la toca: reconciliar lo técnico no es resolverla, y")
    w("`CLAUDE.md` manda señalarla y pedir decisión. Su lectura entera está en el antecesor.")
    w("")
    w("## Lo que no cambia")
    w("")
    w("- `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, y la Enmienda 7 sigue `CANDIDATE`.")
    w("- El piloto con residentes sigue **pospuesto, no cancelado**.")
    w("- La política institucional de retención sigue **pospuesta**.")
    w("- Ninguna magnitud provisional queda aprobada como calibración clínica, y ningún marco curricular queda")
    w("  aprobado: una decisión experimental **no equivale a una aprobación clínica**.")
    w("- Una decisión diferida **no se elimina del registro** ni detiene ninguna línea independiente.")
    w("- Ninguna entrada histórica de ninguno de los dos registros se borra ni se reescribe, y ningún `BEFORE` se")
    w("  actualiza a los valores de hoy.")
    w("")
    return "\n".join(salida) + "\n"
