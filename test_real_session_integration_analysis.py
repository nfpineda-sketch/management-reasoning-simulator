"""Las SIETE comprobaciones de que un lector o escritor del laboratorio funciona DENTRO DE UNA SESION REAL.

POR QUE EXISTE ESTA CAPA, con la evidencia que ya hay
-----------------------------------------------------
El mandato vigente lo dice con estas palabras: «cada nuevo lector o escritor del laboratorio debe comprobarse dentro
de una sesion real. **No basta con que pase su arnes aislado**». La razon no es una preferencia de estilo: es un
patron que este repositorio ya pago tres veces, las tres medidas y ninguna supuesta.

* `TD-850`: dos lectores pasaban su arnes sobre diccionarios construidos a mano y el panel los mostraba; en una
  sesion real devolvian **cero** lecturas, porque la sesion de sombra no publicaba los dos atributos que
  `candidate_lab.session` le pide **por nombre** y porque la primera version buscaba un observable DERIVADO entre
  los CANALES de estado. Su propia nota dice que la forma del defecto «no tiene hoy una guarda generica».
* `app.py` llamaba `_t(...)` en tres manejadores de error donde el nombre nunca estuvo ligado: tres `NameError` en
  el camino que le dice a un residente por que su encuentro no se pudo generar. Ningun arnes recorria ese camino.
* `TD-446`: una pantalla existia, estaba probada y **no era alcanzable desde la aplicacion**. Existir y ser
  alcanzable son dos cosas, y solo la segunda es integracion.

Este modulo es la **primitiva reutilizable** que convierte esas tres lecciones en una guarda. No son siete pruebas
sueltas: son siete comprobaciones con una firma comun, una declaracion por sujeto y **las dos direcciones medidas**
--muerde cuando el eslabon falta, no muerde cuando esta--. Una guarda que nunca ha fallado no esta probada, asi que
cada comprobacion trae su **rompedor**: una forma declarada de quitar el eslabon, con la que la guarda se mide.

LO QUE ESTE MODULO NO HACE
--------------------------
No calcula fisiologia, no elige ninguna magnitud, no amplia ninguna autoridad, no persiste nada fuera del almacen
temporal que la propia prueba crea y no cambia lo que ve un residente. Es **solo lectura** sobre el laboratorio:
abre una sesion real, la avanza con ordenes que el lector congelado ya entiende, lee y mide.
"""
from __future__ import annotations

import ast
import contextlib
import dataclasses
import functools
import json
import pathlib
from typing import Any, Callable, Mapping, Sequence

RAIZ = pathlib.Path(__file__).resolve().parent

# =================================================================================================================
# 1 · las siete comprobaciones, con lo que cada una demuestra y lo que NO demuestra
# =================================================================================================================
C1_EXISTE = "existencia_del_lector"
C2_DATO = "disponibilidad_del_dato"
C3_PROCEDENCIA = "procedencia"
C4_SESION = "paso_por_la_sesion"
C5_ESCRITURA = "escritura"
C6_PANTALLA = "lectura_en_pantalla"
C7_AUTORIDAD = "persistencia_de_la_autoridad"
#: La OCTAVA, que el mandato del 2026-12-31 anade a las siete en su apartado 26, con estas palabras: «Demostrar que
#: el mecanismo heredado correspondiente dejo de gobernar el dominio transferido». No es una comprobacion de un
#: lector: es de un DOMINIO transferido, y por eso los sujetos del laboratorio la dispensan con una razon medida.
C8_SUSTITUCION = "sustitucion_efectiva"

#: Las ocho, en el orden en que los mandatos las enumeran.
COMPROBACIONES = (C1_EXISTE, C2_DATO, C3_PROCEDENCIA, C4_SESION, C5_ESCRITURA, C6_PANTALLA, C7_AUTORIDAD,
                  C8_SUSTITUCION)
#: Las siete del mandato anterior, conservadas porque una sucesion declarada no borra lo que sucede.
COMPROBACIONES_DE_LAS_SIETE = COMPROBACIONES[:7]

QUE_DEMUESTRA = {
    C1_EXISTE: ("el modulo que debe leer el dato existe y esta registrado donde el censo lo busca, y el atributo "
                "que el consumidor pide POR NOMBRE existe en el objeto vivo de una sesion real -- no en la clase, "
                "no en un diccionario del arnes"),
    C2_DATO: ("el dato esta realmente en el estado cuando el lector lo pide, en el sitio donde el lector lo busca. "
              "Un observable DERIVADO no esta entre los canales de estado: declararlo mal es el defecto de "
              "`TD-850`, y la comprobacion verifica la casa declarada contra la sesion"),
    C3_PROCEDENCIA: ("el valor lleva su origen dentro del dato y no se presenta como de otro motor. La frontera "
                     "concreta: la aplicacion lee el Management Trace con `NO_PROFILE` y por eso su registro no "
                     "lleva NINGUN valor `MODEL_DERIVED`"),
    C4_SESION: ("el valor atraviesa la sesion REAL. `LabSession` y la sombra leen variables del PROCESO, asi que "
                "pasarlas solo en el diccionario de la sesion no abre nada: la comprobacion lo mide en vez de "
                "suponerlo"),
    C5_ESCRITURA: ("lo que se escribe queda escrito, UNA VEZ y de forma idempotente, y lo que el lector produjo "
                   "esta dentro de la evidencia escrita -- no solo en memoria"),
    C6_PANTALLA: ("llega a una pantalla real, y la pantalla es ALCANZABLE desde la aplicacion. Son dos medidas "
                  "distintas y se informan por separado, porque `TD-446` es el precedente de una pantalla que "
                  "existia, estaba probada y no era alcanzable"),
    C7_AUTORIDAD: ("la declaracion de autoridad que el sujeto publica se RE-DERIVA en cada minuto y no queda "
                   "congelada en la apertura. Se mide de dos formas: por AST, que el lector vivo se consulta "
                   "dentro del cuerpo de la funcion por minuto; y por conducta, cambiando lo que el lector vivo "
                   "responde entre dos minutos y comprobando que la declaracion lo sigue"),
    C8_SUSTITUCION: ("el mecanismo heredado que producia el dominio transferido dejo de GOBERNARLO: en un recorrido "
                     "completo por las pantallas reales ni una de sus escrituras del dominio aterriza, el mecanismo "
                     "de sobrescritura de la autoridad deja de dispararse porque no hay nada que reponer, el valor "
                     "que llega a la pantalla es el candidato escrito del nucleo, y con el nucleo impedido de "
                     "escribir el valor NO aparece. Lo ultimo es lo unico que distingue sustituir de corregir: sin "
                     "ello el numero seguiria ahi porque lo calculo el motor heredado"),
}

QUE_NO_DEMUESTRA = (
    "Ninguna de las ocho dice que la fisiologia sea correcta, que una magnitud este aprobada, que una persona "
    "docente haya revisado nada ni que un residente pueda ver esto. Son comprobaciones de INTEGRACION: dicen que "
    "el eslabon existe y por donde pasa el valor, no que el valor sea clinicamente bueno. No confundir corregir "
    "pruebas con integrar fisiologia es justamente la razon de que estas siete se midan aparte."
)

#: Los tres veredictos. `WAIVED` NUNCA cuenta como enlazado: es una dispensa **medida**, con su razon comprobada.
LINKED, BROKEN, WAIVED = "LINKED", "BROKEN", "WAIVED"
#: El prefijo con el que `problems()` NOMBRA el eslabon roto. Un conteo dice que algo se movio; esto dice QUE.
ROTO = "BROKEN_LINK_IN_A_REAL_SESSION"
#: Y el prefijo de una dispensa cuya razon declarada **no** se cumple al medirla. Una dispensa falsa es un problema.
DISPENSA_FALSA = "WAIVER_WHOSE_DECLARED_REASON_IS_NOT_TRUE"


# =================================================================================================================
# 2 · el sujeto: lo que hay que declarar de un lector o escritor para que las siete se le puedan correr
# =================================================================================================================
LAB_READER, RECORD_LAYER, BOUNDARY = "LAB_READER", "RECORD_LAYER", "BOUNDARY"
#: Y el cuarto: un DOMINIO transferido, que es el sujeto de la octava. No es un lector; es lo que la autoridad viva
#: de desarrollo escribe y lo que el motor heredado tiene que dejar de gobernar.
TRANSFERRED_DOMAIN = "TRANSFERRED_DOMAIN"

#: Las casas en las que un lector busca su dato. `TD-850` en una palabra: un observable DERIVADO no esta entre
#: los CANALES de estado, y declarar mal la casa devuelve cero con el dato viajando perfectamente.
DERIVED, CHANNELS, PAYLOAD, RECORD = "derived", "channels", "payload", "record"

#: Quien escribe la evidencia de un sujeto. Son dos capas reales y distintas, cada una con su idempotencia.
WRITER_LAB, WRITER_TRACE_STORE = "candidate_lab.evidence", "clinical_trace_store"


@dataclasses.dataclass(frozen=True)
class Subject:
    """Un lector o escritor del laboratorio, declarado por lo que hace falta para medirlo.

    Cada campo es una **afirmacion comprobable**, no una etiqueta: el atributo se busca en el objeto vivo, la casa
    del dato se verifica contra la sesion, la pantalla se busca en el arbol y se mide su alcance desde la
    aplicacion, y la dispensa de una comprobacion trae su razon, que tambien se mide.
    """

    id: str
    what: str
    kind: str
    #: El modulo que publica el lector, tal como el censo lo nombra (ruta relativa a la raiz).
    publisher: str
    #: El atributo que el consumidor pide POR NOMBRE al objeto de la sesion de sombra. `None` = no pide ninguno.
    shadow_attribute: str | None
    #: El metodo de `LabSession` que lo consume. `None` para un sujeto que no pasa por la sesion del laboratorio.
    session_method: str | None
    #: La bandera de proceso que lo declara, o `None` si viaja sin bandera.
    flag: str | None
    #: La clave bajo la que viajan las lecturas por minuto dentro del registro del lector.
    payload_key: str | None
    #: Los campos que el lector necesita, con la casa en la que los busca. `TD-850` en una linea.
    needs: tuple
    #: Los campos del registro que llevan la procedencia.
    provenance_fields: tuple
    #: QUE lectura lleva la procedencia, porque no siempre es la misma capa: el metodo de sesion que la entrega, o
    #: `None` para el atributo de la sombra. Medido, no supuesto: `blood_gas()` entrega el dato **sin** envoltorio
    #: --la procedencia va en `acid_base_witness()`, que es la que la pagina dibuja-- y `source_control_effect()`
    #: **anade** dos campos de procedencia que el registro crudo de la sombra no trae.
    provenance_reading: str | None = None
    #: La pantalla real, `modulo::funcion`, y el punto de entrada de la aplicacion desde el que debe alcanzarse.
    screen: str | None = None
    entry: str = "app.py"
    #: Una marca literal que la pantalla dibuja de este sujeto, para medir que el valor LLEGO al dibujo.
    screen_marker: str | None = None
    #: La clave bajo la que el sujeto aparece en la evidencia escrita, o la ruta `minutes[].panel` si viaja fundido.
    evidence_key: str | None = None
    #: La funcion que re-deriva la declaracion de autoridad, `modulo::funcion`, y el lector vivo que debe consultar.
    authority_reader: str | None = None
    authority_live: str | None = None
    #: Quien escribe su evidencia. Dos capas reales, cada una con su propia idempotencia medida.
    writer: str = WRITER_LAB
    #: Los campos del dominio transferido, cuando el sujeto ES uno. Vacio = no lo es, y entonces la octava se
    #: dispensa con una razon que se mide. Nunca se infiere: un sujeto lo declara o no lo declara.
    transferred_domain: tuple = ()
    #: Cuantos pasos del recorrido corre la octava. El rompedor lo acorta; nada mas lo toca.
    substitution_steps: int = 5
    #: Las comprobaciones dispensadas, con la razon. La razon se MIDE: una dispensa falsa es un problema.
    waivers: tuple = ()

    def waiver_of(self, check: str) -> str | None:
        for name, reason in self.waivers:
            if name == check:
                return reason
        return None


#: Los sujetos declarados. **Lo que entro en las ultimas integraciones**, no un ejemplo de juguete: la capa del tono
#: (P14-02 / `TD-910`), el soporte aplicado (P14-01), las tres piezas de P13, los dos canales que el laboratorio
#: pide por atributo, el Management Trace determinista y la frontera del punto de los adaptadores.
SUBJECTS = (
    Subject(
        id="tone_support", kind=LAB_READER,
        what="la capa del tono: la orden de norepinefrina, su ejecucion logistica y su efecto fisiologico, que son "
             "tres hechos de tres fuentes y nunca el mismo (P14-02 / TD-910)",
        publisher="runtime_shadow_families.py", shadow_attribute="tone_support_witness",
        session_method="norepinephrine", flag="MRS_CANDIDATE_LAB_NOREPINEPHRINE", payload_key=None,
        # La presion media es el observable DERIVADO del que vive el efecto del tono. No se declara `sbp`: medido,
        # los observables derivados de esta familia son `map`, `hr`, `rr`, `spo2`, `crt_s` y `consciousness_level`,
        # y la sistolica viaja por el panel, no por el derivado.
        needs=(("ordered", RECORD), ("executed", RECORD), ("effect", RECORD), ("map", DERIVED)),
        provenance_fields=("record_type", "is_not", "three_layers", "core_lineage"),
        provenance_reading="norepinephrine",
        screen="candidate_lab/ui.py::page", entry="app.py",
        screen_marker="Norepinephrine \u00b7 the order, its execution and its effect",
        evidence_key="norepinephrine",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="acid_base", kind=LAB_READER,
        what="el gas del nucleo con el candidato que el propio nucleo valido, que NO es el gas de este paciente "
             "(P13-01 / GI-D3)",
        publisher="runtime_shadow_families.py", shadow_attribute="acid_base_witness",
        session_method="blood_gas", flag="MRS_CANDIDATE_LAB_ACID_BASE", payload_key="readings",
        needs=(("ph", PAYLOAD), ("bicarbonate", PAYLOAD)),
        provenance_fields=("record_type", "is_not"),
        provenance_reading="acid_base_witness",
        screen="candidate_lab/ui.py::page", entry="app.py",
        screen_marker="Acid-base \u00b7 the candidate the core already validated",
        evidence_key="acid_base_witness",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="perfusion_labels", kind=LAB_READER,
        what="las dos palabras que nombran el relleno capilar del nucleo (P13-03 / TD-847)",
        publisher="runtime_shadow_families.py", shadow_attribute="perfusion_labels_witness",
        session_method="perfusion_labels", flag="MRS_CANDIDATE_LAB_PERFUSION_LABELS", payload_key="by_minute",
        # La casa declarada es el DEFECTO de `TD-850` puesto del derecho: `crt_s` es un observable DERIVADO y no
        # esta entre los canales de estado. La comprobacion 2 lo verifica contra la sesion real.
        needs=(("crt_s", DERIVED),),
        provenance_fields=("record_type", "is_not"),
        screen="candidate_lab/ui.py::page", entry="app.py", screen_marker="Peripheral perfusion",
        evidence_key="minutes[].panel.peripheral_perfusion",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="consciousness_word", kind=LAB_READER,
        what="la palabra del estado mental que corresponde al nivel entero del nucleo (P13-05 / C-D4)",
        publisher="runtime_shadow_families.py", shadow_attribute="consciousness_word_witness",
        session_method="consciousness_words", flag="MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD", payload_key="by_minute",
        needs=(("consciousness_level", DERIVED),),
        provenance_fields=("record_type", "is_not"),
        screen="candidate_lab/ui.py::page", entry="app.py", screen_marker="Mental status",
        evidence_key="minutes[].panel.mental_status",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="work_of_breathing", kind=LAB_READER,
        what="la palabra del esfuerzo respiratorio que sale del volumen del nucleo, que es la RESPUESTA "
             "FISIOLOGICA del par del mandato y no el soporte aplicado (P14-03 / TD-1800)",
        publisher="runtime_shadow_families.py", shadow_attribute="work_of_breathing_witness",
        session_method="work_of_breathing_words", flag="MRS_CANDIDATE_LAB_WORK_OF_BREATHING",
        payload_key="by_minute",
        # La casa del numero es el CANAL de estado `V` y no un observable derivado: la circulacion del motor no
        # viaja en `derived`, y la tabla de comparacion certificada del nucleo la declara `exact` contra `state.V`.
        needs=(("V", CHANNELS),),
        provenance_fields=("record_type", "is_not", "open_question", "read_from"),
        screen="candidate_lab/ui.py::page", entry="app.py", screen_marker="Work of breathing",
        evidence_key="minutes[].panel.work_of_breathing",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="state_channels", kind=LAB_READER,
        what="los canales de estado del nucleo por minuto, que es lo que rescato cinco invariantes (P11-01 / "
             "TD-710) y de donde sale tambien el soporte APLICADO (P14-01)",
        publisher="runtime_shadow_families.py", shadow_attribute="state_channels",
        session_method="state_channels", flag=None, payload_key=None,
        needs=(("fio2", CHANNELS), ("hb", CHANNELS)),
        provenance_fields=(),
        screen="candidate_lab/ui.py::page", entry="app.py", screen_marker="Respiratory support",
        evidence_key="minutes[].panel.respiratory_support",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
        waivers=((C3_PROCEDENCIA, "los canales son el estado crudo del nucleo y no llevan un registro con su "
                                  "propia procedencia: la procedencia la pone la CELDA del panel que los lee, y "
                                  "eso se mide en la comprobacion de pantalla"),),
    ),
    Subject(
        id="lactate_sensitivity", kind=LAB_READER,
        what="la serie de lactato en cada posicion DECLARADA de la banda de tau_L, que es la constante que decide "
             "el signo de la respuesta (TD-701)",
        publisher="runtime_shadow.py", shadow_attribute="lactate_sensitivity",
        session_method="lactate_sensitivity", flag=None, payload_key=None,
        needs=(("positions", RECORD), ("band", RECORD)),
        provenance_fields=("is_not",), provenance_reading="lactate_sensitivity",
        screen="candidate_lab/ui.py::page", entry="app.py",
        screen_marker="Lactate \u00b7 the field is here, and this is why it does not move",
        evidence_key="lactate_sensitivity",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="source_control_effect", kind=LAB_READER,
        what="lo que controlar la fuente cambio en el paciente, como diferencia entre dos corridas del mismo "
             "insumo capturado (P11-06)",
        publisher="runtime_shadow.py", shadow_attribute="source_control_effect",
        session_method="source_control_effect", flag=None, payload_key=None,
        needs=(("counterfactual", RECORD),),
        provenance_fields=("counterfactual", "what_control_does_not_mean", "is_not"),
        provenance_reading="source_control_effect",
        screen="candidate_lab/ui.py::page", entry="app.py",
        screen_marker="What controlling the source changed in the patient",
        evidence_key="source_control_effect",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
    ),
    Subject(
        id="replay_primitive", kind=LAB_READER,
        what="la primitiva unica de repeticion que la capa declarada entrega y por la que pasa toda lectura nueva",
        publisher="runtime_shadow.py", shadow_attribute="replay_primitive",
        session_method="replay_primitive", flag=None, payload_key=None,
        needs=(), provenance_fields=(),
        screen=None, entry="app.py", screen_marker=None,
        evidence_key="replay_digest",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
        waivers=((C2_DATO, "no entrega un dato por minuto: entrega el MEDIO por el que se repite el insumo "
                           "capturado, y lo que se comprueba de el es que sea invocable y que devuelva algo"),
                 (C3_PROCEDENCIA, "no es un registro con campos: es una primitiva"),
                 (C6_PANTALLA, "ninguna pantalla lo dibuja; lo que llega a la pantalla son las lecturas que se "
                               "construyen con el, y cada una tiene su propia comprobacion de pantalla")),
    ),
    Subject(
        id="management_trace", kind=RECORD_LAYER,
        what="el Management Trace determinista: el registro de un encuentro terminado, leido de sus propios "
             "eventos, sin IA (FD-CT-12 a FD-CT-20)",
        publisher="clinical_trace.py", shadow_attribute=None, session_method=None, flag=None,
        payload_key=None,
        needs=(("steps", RECORD), ("encounter", RECORD)),
        provenance_fields=("schema", "version"),
        screen="clinical_trace_view.py::render", entry="app.py",
        screen_marker="Recorded Management Trace",
        evidence_key="events_digest", writer=WRITER_TRACE_STORE,
        authority_reader=None, authority_live=None,
        waivers=((C1_EXISTE, "no se pide por atributo a ninguna sesion de sombra: lee los eventos que el INTENTO "
                             "ya guarda, y lo que se comprueba de su existencia es que su modulo este y que la "
                             "pantalla de la aplicacion lo lea con el perfil que declara"),
                 (C7_AUTORIDAD, "no publica ninguna declaracion de autoridad, y eso se mide: ningun campo de su "
                                "registro nombra una autoridad en tiempo de ejecucion")),
    ),
    Subject(
        id="adapter_point", kind=BOUNDARY,
        what="la frontera del punto de los adaptadores: la unica validacion de un punto de desarrollo, con sus "
             "cinco categorias (TD-862 / TD-865 / TD-922)",
        publisher="runtime_shadow_families.py", shadow_attribute=None, session_method="identity", flag=None,
        payload_key=None,
        needs=(("parameter_point", RECORD), ("parameter_snapshot", RECORD)),
        provenance_fields=("parameter_provenance",),
        screen="candidate_lab/ui.py::page", entry="app.py", screen_marker="parameter_point",
        evidence_key="candidate.parameter_point",
        authority_reader="candidate_lab/identity.py::candidate",
        authority_live="candidate_lab.identity.lineage_record",
        waivers=((C1_EXISTE, "no es un lector que la sesion pida por atributo: es un VALIDADOR, y lo que se "
                             "comprueba de su existencia es que la funcion unica este en su modulo y que las "
                             "cinco categorias esten declaradas en el codigo"),),
    ),
)

#: La razon por la que un sujeto que NO es un dominio transferido dispensa la octava. Es una sola, es la misma para
#: todos y se MIDE en `waiver_problems`: ninguno de ellos declara un dominio transferido, y el laboratorio se niega
#: por su propia compuerta a correr en un proceso que nombre una bandera de autoridad, asi que su sesion real no
#: puede ser la que la octava necesita.
DISPENSA_DE_LA_OCTAVA = ("no es un dominio transferido: ninguna concesion de autoridad nombra sus campos, y el "
                         "laboratorio se niega por su propia compuerta a correr en un proceso que nombre una "
                         "bandera de autoridad, asi que su sesion real no es la que la octava mide. La octava se "
                         "exige al sujeto que SI es un dominio transferido")

#: El dominio transferido vivo: la presion de GI. Es el unico sujeto al que la octava se le exige, porque es el unico
#: dominio con autoridad viva de desarrollo (`perfusion` esta registrado y NO vivo). Dispensa las siete anteriores
#: porque no es un lector del laboratorio: no se le pide ningun atributo a la sombra, no pasa por `LabSession`, no
#: escribe expediente y no publica declaracion de autoridad propia --la publica el sitio--. Las razones se miden en
#: `waiver_problems`, campo por campo.
PRESSURE_DOMAIN_SUBJECT = Subject(
    id="gi_pressure_domain", kind=TRANSFERRED_DOMAIN,
    what="el dominio transferido vivo: la presion arterial de la hemorragia digestiva (`sbp`, `dbp`, `map`), que la "
         "autoridad viva de desarrollo escribe y que el motor heredado tiene que dejar de gobernar (P14-SUB)",
    publisher="substitution_site/__init__.py", shadow_attribute=None, session_method=None,
    flag="MRS_PHASE14_SUBSTITUTION", payload_key=None,
    needs=(("sbp", DERIVED), ("dbp", DERIVED), ("map", DERIVED)),
    provenance_fields=(), screen=None, entry="app.py", screen_marker=None, evidence_key=None,
    authority_reader=None, authority_live=None,
    transferred_domain=("sbp", "dbp", "map"),
    waivers=((C1_EXISTE, "no es un lector: no se le pide ningun atributo por nombre a la sesion de sombra, y lo que "
                         "la octava comprueba de su existencia es que la capa que invierte el orden este en el "
                         "arbol y que la propiedad del dominio se resuelva antes de la evolucion del turno"),
             (C2_DATO, "la octava mide su propia disponibilidad, y la mide mejor: no pregunta si el dato esta, "
                       "pregunta QUIEN lo puso y si el motor heredado dejo de ponerlo"),
             (C3_PROCEDENCIA, "su procedencia no viaja en campos de un registro de lector: es el candidato escrito "
                              "del propio sitio de autoridad, y la octava lo compara con el valor del estado"),
             (C4_SESION, "no pasa por `LabSession`: su sesion real es la PAGINA, y el laboratorio se niega a correr "
                         "en un proceso que nombre una bandera de autoridad, asi que no podria ser la otra"),
             (C5_ESCRITURA, "no escribe expediente del laboratorio: lo que escribe es el estado del encuentro, y la "
                            "octava mide exactamente esa escritura"),
             (C6_PANTALLA, "la octava lee la pantalla real de la pagina dentro de su propia medicion, que es mas "
                           "estricto que buscar una marca: compara lo que la pantalla dice con y sin la capa"),
             (C7_AUTORIDAD, "no publica declaracion de autoridad propia: la publica el sitio, y su persistencia ya "
                            "la mide la septima sobre el sujeto que si la publica")),
)


def _with_the_eighth_waived(subjects: Sequence[Subject]) -> tuple:
    """Los sujetos que NO son un dominio transferido, con la octava dispensada por la unica razon que la explica.

    Se hace aqui y no a mano en cada sujeto porque la razon es **la misma** para todos y repetirla once veces
    invitaria a que once copias se separaran. `waiver_problems` la mide igual, sujeto por sujeto.
    """
    return tuple(subject if subject.transferred_domain
                 else dataclasses.replace(
                     subject, waivers=tuple(subject.waivers) + ((C8_SUSTITUCION, DISPENSA_DE_LA_OCTAVA),))
                 for subject in subjects)


SUBJECTS = _with_the_eighth_waived(SUBJECTS) + (PRESSURE_DOMAIN_SUBJECT,)

SUBJECTS_BY_ID = {subject.id: subject for subject in SUBJECTS}


# =================================================================================================================
# 3 · alcanzabilidad: existir y ser alcanzable son dos cosas (TD-446)
# =================================================================================================================
@functools.lru_cache(maxsize=None)
def _module_file(module: str) -> pathlib.Path | None:
    directo = RAIZ / (module.replace(".", "/") + ".py")
    if directo.exists():
        return directo
    paquete = RAIZ / module.replace(".", "/") / "__init__.py"
    return paquete if paquete.exists() else None


@functools.lru_cache(maxsize=None)
def _imports_of(module: str) -> tuple:
    """Los modulos que `module` nombra en un `import`, **con los relativos resueltos**.

    Se declara por que esto no reutiliza tal cual `test_derived_documents_analysis.cierre_de_importaciones`: esa
    funcion **omite** los `from . import x` (`not nodo.level`), de modo que un paquete que se recorre por dentro
    --`candidate_lab`, `perfusion_view`, `phase5_families`-- queda sin recorrer. Para preguntar «¿la aplicacion
    ALCANZA esta pantalla?» eso importa: `candidate_lab/ui.py` llega a `candidate_lab/session.py` por un import
    relativo. El cierre de aqui es un **superconjunto** del de alla, y una guarda lo comprueba.
    """
    path = _module_file(module)
    if path is None:
        return ()
    es_paquete = path.name == "__init__.py"
    paquete = module if es_paquete else ".".join(module.split(".")[:-1])
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:                                              # pragma: no cover - hoy no hay ninguno
        return ()
    salida: list = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            salida += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                partes = paquete.split(".") if paquete else []
                base = ".".join(partes[:len(partes) - (node.level - 1)]) if node.level > 1 else paquete
                raiz = f"{base}.{node.module}" if node.module else base
            else:
                raiz = node.module or ""
            if not raiz:
                continue
            salida.append(raiz)
            salida += [f"{raiz}.{alias.name}" for alias in node.names]
    return tuple(salida)


@functools.lru_cache(maxsize=None)
def reaches(entry: str, *, limit: int = 20000) -> frozenset:
    """Los modulos DEL ARBOL que `entry` alcanza al importar, por AST, con los relativos resueltos.

    Cota superior barata y **convergente**: `limit` esta para que un ciclo no cuelgue, no para truncar. Una guarda
    comprueba que el cierre converge (el mismo resultado con el limite multiplicado por diez).
    """
    pendientes, vistos = [entry], set()
    while pendientes and len(vistos) < limit:
        actual = pendientes.pop()
        if actual in vistos:
            continue
        vistos.add(actual)
        if _module_file(actual) is None:
            continue
        pendientes += list(_imports_of(actual))
    return frozenset(m for m in vistos if _module_file(m) is not None)


def module_of(path: str) -> str:
    """El nombre de modulo de una ruta del arbol: `candidate_lab/ui.py` -> `candidate_lab.ui`."""
    texto = str(path)
    return texto[:-3].replace("/", ".") if texto.endswith(".py") else texto.replace("/", ".")


def calls_in(path: str, function: str, needles: Sequence[str]) -> dict:
    """Que nombres de `needles` aparecen DENTRO del cuerpo de `function` en `path`, por AST y no por texto.

    Es lo que distingue «el modulo nombra el lector vivo» de «la funcion por minuto lo consulta»: la diferencia
    entre leer la autoridad una vez al abrir y releerla en cada minuto.
    """
    archivo = RAIZ / str(path)
    if not archivo.is_file():
        return {"found": False, "why": f"{path} no existe"}
    try:
        tree = ast.parse(archivo.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:                                              # pragma: no cover
        return {"found": False, "why": f"{path} no se puede leer como python"}
    objetivo = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == str(function).split(".")[-1]:
            objetivo = node
            break
    if objetivo is None:
        return {"found": False, "why": f"{path}::{function} no esta en el arbol sintactico"}
    cuerpo = ast.dump(objetivo)
    return {"found": True, "hits": tuple(sorted(n for n in needles if n in cuerpo)),
            "missing": tuple(sorted(n for n in needles if n not in cuerpo))}


# =================================================================================================================
# 4 · la sonda: UNA sesion real, compartida por las siete comprobaciones
# =================================================================================================================
#: Las cuatro variables sin las que el laboratorio no abre, y las cinco banderas de lectura que se declaran.
BASE_ENV = {"MRS_CANDIDATE_LAB": "on", "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_OFFLINE_CASES": "1"}
READER_FLAGS = ("MRS_CANDIDATE_LAB_ACID_BASE", "MRS_CANDIDATE_LAB_PERFUSION_LABELS",
                "MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD", "MRS_CANDIDATE_LAB_RESPIRATORY_SUPPORT",
                "MRS_CANDIDATE_LAB_NOREPINEPHRINE", "MRS_CANDIDATE_LAB_WORK_OF_BREATHING")
CASE = "gi_bleed_57m"
#: Las dos ordenes con las que se avanza. Las dos las entiende el lector congelado tal como estan escritas, y una de
#: ellas es la que hace que la capa del tono tenga algo que decir.
ORDERS = ("start norepinephrine at 8 mcg/min", "transfuse 1 unit of packed red blood cells")


class Probe:
    """La sesion real abierta una vez, con lo que las siete comprobaciones necesitan leer de ella.

    No se construye a mano en una prueba: se abre con `open_probe`, que pone las variables en el entorno del
    PROCESO. Esa es la mitad de la comprobacion 4 y por eso no se puede saltar.
    """

    def __init__(self, session: Any, store: str, *, shadow: Any = None, drawn: str | None = None,
                 parent: "Probe | None" = None):
        self.session = session
        self.store = str(store)
        self._shadow = shadow
        self._drawn = drawn
        #: Las tres cosas caras se calculan una vez y se comparten, tambien con una sonda derivada: el expediente,
        #: la base del intento y el dibujo de la pagina.
        self._parent = parent
        self._lab_write = None if parent is None else parent._lab_write
        self._trace = None if parent is None else parent._trace
        self._trace_write = None if parent is None else parent._trace_write

    @property
    def shadow(self) -> Any:
        return self._shadow if self._shadow is not None else self.session.enc.shadow

    @property
    def minutes(self) -> list:
        return [int(item.minute) for item in self.session.core_minutes]

    @property
    def derived(self) -> dict:
        import runtime_shadow_families as fam
        return {int(k): dict(v) for k, v in (fam._derived_minutes_of(self.session.enc.shadow.runner) or {}).items()}

    @property
    def channels(self) -> dict:
        return {int(k): dict(v or {}) for k, v in (self.session.state_channels() or {}).items()}

    def read(self, subject: Subject) -> Any:
        """Lo que el sujeto entrega POR LA SESION real. Para el Management Trace, por el INTENTO almacenado."""
        if subject.session_method:
            return getattr(self.session, subject.session_method)()
        if subject.id == "management_trace":
            return self.trace()
        return None

    # -- el Management Trace: su sesion real es un INTENTO almacenado, no el laboratorio --------------------
    def trace_store(self) -> dict:
        """Un intento REAL: una base de cuentas de verdad, un residente, un intento completado y sus eventos.

        Se construye igual que la cohorte con la que `test_clinical_trace_store.py` mide esta capa --SQLite en un
        directorio temporal-- porque la pregunta de la comprobacion 4 para este sujeto es si el valor atraviesa un
        intento almacenado, y un diccionario no es un intento.
        """
        if self._trace is None:
            import time
            import uuid
            import clinical_trace_example as example
            from account_store import AccountStore
            from clinical_trace_store import ClinicalTraceStore
            cuentas = AccountStore(f"sqlite:///{pathlib.Path(self.store) / 'probe_accounts.sqlite3'}",
                                   allow_sqlite=True)
            with cuentas._transaction(write=True) as connection:
                user_id = uuid.uuid4().hex
                cuentas._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                                 (user_id, "probe-resident", "unused-probe-password-hash", "resident", 2,
                                  int(time.time())))
                token = cuentas._new_session(connection, user_id)
            attempt_id = cuentas.create_attempt(token, "R1-03", {"presentation": "Real session integration probe"})
            cuentas.save_attempt(token, attempt_id,
                                 {"schema_version": "mrs_attempt_v1",
                                  "session": {"review_completed": True, "selected_case": CASE,
                                              "management_trace": example.events()}},
                                 status="completed")
            self._trace = {"accounts": cuentas, "store": ClinicalTraceStore(cuentas), "token": token,
                           "attempt_id": attempt_id}
        return self._trace

    def trace_record(self) -> dict:
        """El intento tal como la base lo devuelve. Es lo que la pantalla de la aplicacion recibe."""
        found = self.trace_store()
        return dict(found["accounts"].get_attempt(found["token"], found["attempt_id"]) or {})

    def trace(self) -> dict:
        """El Management Trace leido del intento almacenado **como lo lee la aplicacion**, con su propio perfil."""
        import clinical_trace_view as view
        return dict(view.trace_of(self.trace_record()) or {})

    # -- la escritura, medida UNA vez y compartida ----------------------------------------------------------
    def lab_write(self) -> dict:
        """Escribe el MISMO expediente dos veces en el almacen real y mide que quedo escrito una sola vez."""
        if self._lab_write is None:
            from candidate_lab import evidence
            antes = set(evidence.stored(self.store))
            expediente = self.session.dossier("real_session_integration")
            primera = evidence.write(expediente, store=self.store)
            segunda = evidence.write(expediente, store=self.store)
            despues = set(evidence.stored(self.store))
            self._lab_write = {"dossier": expediente,
                               "first": {k: primera[k] for k in ("written", "already_there", "same_content")},
                               "second": {k: segunda[k] for k in ("written", "already_there", "same_content")},
                               "files_this_dossier_added": len(despues - antes),
                               "the_two_writes_name_the_same_file": primera["path"] == segunda["path"]}
        return self._lab_write

    def trace_write(self) -> dict:
        """Pide dos veces la representacion del MISMO intento y mide que hay una sola fila."""
        if self._trace_write is None:
            found = self.trace_store()
            store, token, attempt_id = found["store"], found["token"], found["attempt_id"]
            primera = store.record(token, attempt_id)
            segunda = store.record(token, attempt_id)
            filas = store.representations(token, attempt_id)
            self._trace_write = {"rows": len(filas),
                                 "same_digest": primera["trace_digest"] == segunda["trace_digest"],
                                 "same_created_at": primera["created_at"] == segunda["created_at"],
                                 "events_digest": primera.get("events_digest"),
                                 "supersedes": primera.get("supersedes"),
                                 "stored": primera}
        return self._trace_write

    def raw(self, subject: Subject) -> Any:
        """Lo que el ATRIBUTO de la sombra entrega, antes de que la sesion lo filtre."""
        if not subject.shadow_attribute:
            return None
        reader = getattr(self.shadow, subject.shadow_attribute, None)
        return None if reader is None else reader()

    def with_shadow(self, shadow: Any) -> "Probe":
        """La MISMA sesion real con la sombra sustituida. Es como se rompe un eslabon sin tocar ningun global."""
        return Probe(self.session, self.store, shadow=shadow, drawn=self._drawn, parent=self)

    def drawn(self) -> str:
        if self._drawn is None:
            self._drawn = draw_the_lab_page(self.session)
        return self._drawn


@contextlib.contextmanager
def open_probe(monkeypatch, store: str, *, flags: Sequence[str] = READER_FLAGS, orders: Sequence[str] = ORDERS,
               in_the_process: bool = True):
    """Abre UNA sesion real del laboratorio y la avanza. `in_the_process=False` es el rompedor de la comprobacion 4.

    Las variables van al entorno del PROCESO con `monkeypatch.setenv`, no en un diccionario: medido, construir solo
    el diccionario de `LabSession` **no abre la sombra**, porque `pilot_acceptance.Encounter` lee `os.environ`.
    """
    from candidate_lab import session as lab
    entorno = {**BASE_ENV, "MRS_CANDIDATE_LAB_STORE": str(store), **{name: "on" for name in flags}}
    if in_the_process:
        for clave, valor in entorno.items():
            monkeypatch.setenv(clave, valor)
        for clave in set(READER_FLAGS) - set(flags):
            monkeypatch.delenv(clave, raising=False)
    else:
        for clave in tuple(entorno) + tuple(READER_FLAGS):
            monkeypatch.delenv(clave, raising=False)
    ses = lab.LabSession(CASE, entorno)
    ses.require_configuration()
    for text in orders:
        ses.order(str(text))
    yield Probe(ses, store)


# -- la pantalla, dibujada de verdad -----------------------------------------------------------------------------
class RecordingScreen:
    """Un Streamlit de mentira que anota lo que la pagina dibuja. Es el patron que este repositorio ya usa.

    Se declara la reutilizacion: la forma es la de `test_curricular_chain_analysis.FakeStreamlit`, con los metodos
    que la pagina del laboratorio necesita y que aquella no tiene (`info`, `success`, `dataframe`, `markdown`,
    `rerun`). No hay servidor y no hay navegador: la pagina solo dibuja, asi que se la mide anotando lo que dibujo.
    """

    def __init__(self, *, press: bool = False, choose: Any = None):
        self.session_state: dict = {}
        self.drawn: list = []
        self.errors: list = []
        self.stopped = False
        self._press, self._choose = bool(press), choose

    def _say(self, kind: str, value: Any) -> None:
        self.drawn.append({"kind": kind, "text": value})

    def title(self, text="", *a, **k): self._say("title", text)
    def header(self, text="", *a, **k): self._say("header", text)
    def subheader(self, text="", *a, **k): self._say("subheader", text)
    def markdown(self, text="", *a, **k): self._say("markdown", text)
    def write(self, text="", *a, **k): self._say("write", text)
    def caption(self, text="", *a, **k): self._say("caption", text)
    def warning(self, text="", *a, **k): self._say("warning", text)
    def info(self, text="", *a, **k): self._say("info", text)
    def success(self, text="", *a, **k): self._say("success", text)
    def code(self, text="", *a, **k): self._say("code", text)
    def table(self, rows=None, *a, **k): self._say("table", rows)
    def dataframe(self, rows=None, *a, **k): self._say("dataframe", rows)
    def metric(self, label="", value="", *a, **k): self._say("metric", {"label": label, "value": value})
    def divider(self, *a, **k): self._say("divider", "")
    def rerun(self, *a, **k): self._say("rerun", "")

    def error(self, text="", *a, **k):
        self.errors.append(text)
        self._say("error", text)

    def expander(self, label="", *a, **k):
        self._say("expander", label)
        return contextlib.nullcontext()

    def columns(self, spec, *a, **k):
        count = spec if isinstance(spec, int) else len(list(spec))
        return [self for _ in range(count)]

    def radio(self, label, options, index=0, **k):
        self._say("radio", {"label": label, "options": list(options)})
        opciones = list(options)
        return self._choose if self._choose in opciones else opciones[index]

    def selectbox(self, label, options, index=0, **k):
        return self.radio(label, options, index, **k)

    def text_area(self, label="", value="", **k):
        self._say("text_area", {"label": label, "value": value})
        return value

    def text_input(self, label="", value="", **k):
        self._say("text_input", {"label": label, "value": value})
        return value

    def checkbox(self, label="", value=False, **k):
        self._say("checkbox", label)
        return bool(value)

    def button(self, label="", **k):
        self._say("button", label)
        return self._press

    def download_button(self, label="", *a, **k):
        self._say("download_button", label)
        return False

    def stop(self):
        self.stopped = True
        raise _Stopped()

    def text(self) -> str:
        return "\n".join(json.dumps(item["text"], ensure_ascii=False, default=str) for item in self.drawn)


class _Stopped(Exception):
    """Lo que `st.stop()` hace aqui: cortar la pagina."""


def draw_the_lab_page(session: Any) -> str:
    """Dibuja la pagina REAL del laboratorio sobre esta sesion y devuelve todo lo que dibujo, como texto."""
    import candidate_lab.ui as ui
    screen = RecordingScreen()
    screen.session_state[ui.SESSION_KEY] = session
    screen.session_state[ui.TURNS_KEY] = []
    decision = {"enabled": True, "problems": []}
    try:
        ui.page(screen, decision)
    except _Stopped:                                                 # pragma: no cover - la pagina no se detiene
        pass
    return screen.text()


def draw_the_trace(record: Mapping, *, audience: str = "resident") -> str:
    """Dibuja la pantalla REAL del Management Trace sobre un intento y devuelve lo que dibujo."""
    import clinical_trace_view as view
    screen = RecordingScreen()
    original = view.st
    view.st = screen
    try:
        view.render(dict(record), audience=audience, key="probe", heading=True)
    finally:
        view.st = original
    return screen.text()


# =================================================================================================================
# 5 · las siete comprobaciones
# =================================================================================================================
def _row(check: str, verdict: str, evidence: Mapping, how: str) -> dict:
    return {"check": check, "verdict": verdict, "evidence": dict(evidence), "how": how}


def _waived(subject: Subject, check: str, measured: Mapping) -> dict | None:
    """Si el sujeto dispensa esta comprobacion, la fila de la dispensa **con su razon medida**."""
    reason = subject.waiver_of(check)
    if reason is None:
        return None
    return _row(check, WAIVED, {"reason": reason, **dict(measured)},
                "una dispensa declarada, cuya razon se mide aparte en `waiver_problems`")


def check_exists(subject: Subject, probe: Probe) -> dict:
    """1 · Existencia del lector: el modulo esta donde el censo lo busca y el atributo existe en el objeto VIVO."""
    publisher = (RAIZ / subject.publisher).is_file()
    medido: dict = {"publisher": subject.publisher, "publisher_exists": publisher}
    waived = _waived(subject, C1_EXISTE, medido)
    if waived is not None:
        if subject.id == "adapter_point":
            import runtime_shadow_families as fam
            waived["evidence"].update({"single_validator": callable(getattr(fam, "require_point", None)),
                                       "categories": len(getattr(fam, "CATEGORIES", ()))})
        return waived
    attr = subject.shadow_attribute
    reader = getattr(probe.shadow, attr, None) if attr else None
    medido.update({"attribute": attr, "on_the_live_shadow": reader is not None, "callable": callable(reader)})
    if not publisher:
        return _row(C1_EXISTE, BROKEN, medido, "el modulo que debe publicar el lector no esta en el arbol")
    if reader is None:
        return _row(C1_EXISTE, BROKEN, medido,
                    f"la sesion de sombra NO publica `{attr}`: el consumidor lo pide por nombre y cae a vacio en "
                    "silencio, que es exactamente `TD-850`")
    if not callable(reader):
        return _row(C1_EXISTE, BROKEN, medido, f"`{attr}` existe y no es invocable")
    return _row(C1_EXISTE, LINKED, medido,
                "se pide por `getattr` al objeto que la sesion real abrio, no a la clase ni a un diccionario")


def check_data_available(subject: Subject, probe: Probe) -> dict:
    """2 · Disponibilidad del dato: esta en el estado cuando el lector lo pide, **en la casa que el lector declara**."""
    medido: dict = {"needs": list(subject.needs)}
    waived = _waived(subject, C2_DATO, medido)
    if waived is not None:
        if subject.id == "replay_primitive":
            waived["evidence"]["the_primitive_is_callable"] = probe.session.replay_primitive() is not None
        return waived
    salida = probe.read(subject)
    filas = _by_minute(subject, salida)
    medido["minutes_with_a_reading"] = len(filas)
    homes: dict = {}
    for field, home in subject.needs:
        if home == RECORD:
            # Un sujeto cuyo dato NO viaja por minuto: el campo esta en el registro mismo.
            presente = isinstance(salida, Mapping) and salida.get(field) not in (None, {}, [], "")
            homes[field] = {"home": home, "present": bool(presente)}
            continue
        if home == DERIVED:
            fuente = probe.derived
        elif home == CHANNELS:
            fuente = probe.channels
        else:
            fuente = filas
        if not fuente:
            homes[field] = {"home": home, "present": False, "why": f"no hay ninguna fila en `{home}`"}
            continue
        primera = dict(fuente[sorted(fuente)[0]] or {})
        presente = primera.get(field) is not None
        # La otra mitad de `TD-850`: un DERIVADO no esta entre los canales. Se mide la casa EQUIVOCADA tambien.
        otra = probe.channels if home == DERIVED else (probe.derived if home == CHANNELS else {})
        en_la_otra = bool(otra) and dict(otra[sorted(otra)[0]] or {}).get(field) is not None
        homes[field] = {"home": home, "present": presente, "also_in_the_other_home": en_la_otra}
    medido["fields"] = homes
    rotos = [field for field, dato in homes.items() if not dato["present"]]
    # La regla de «cero lecturas» pide un payload POR MINUTO declarado: es el caso de `TD-850` y solo ese. Un
    # sujeto cuyo dato viaja en el registro --las tres capas del tono, la banda del lactato-- no tiene filas, y
    # exigirselas seria medir otra cosa.
    if subject.payload_key is not None and not filas:
        return _row(C2_DATO, BROKEN, medido,
                    "el lector devolvio CERO lecturas en una sesion real: pasar su arnes no demostro nada")
    if rotos:
        return _row(C2_DATO, BROKEN, medido,
                    f"el dato no esta donde el lector lo busca: {', '.join(rotos)}. Es la causa raiz de `TD-850`: "
                    "un observable DERIVADO buscado entre los canales de estado devuelve cero con el dato viajando")
    return _row(C2_DATO, LINKED, medido,
                "cada campo se busca en la casa declarada y se mide tambien en la otra, para que la casa no sea "
                "una etiqueta")


def check_provenance(subject: Subject, probe: Probe) -> dict:
    """3 · Procedencia: el valor lleva su origen y no se presenta como de otro motor."""
    medido: dict = {"fields": list(subject.provenance_fields)}
    waived = _waived(subject, C3_PROCEDENCIA, medido)
    if waived is not None:
        return waived
    if subject.provenance_reading:
        registro = getattr(probe.session, subject.provenance_reading)()
        medido["read_from"] = f"LabSession.{subject.provenance_reading}()"
    elif subject.shadow_attribute:
        registro = probe.raw(subject)
        medido["read_from"] = f"shadow.{subject.shadow_attribute}()"
    else:
        registro = probe.read(subject)
        medido["read_from"] = "el registro del sujeto"
    if subject.id == "management_trace":
        return _frontier_of_the_trace(registro, medido)   # el registro que la PANTALLA de la aplicacion recibe
    if subject.id == "adapter_point":
        return _provenance_of_the_point(probe, medido)
    # Un campo de procedencia cuenta como llevado cuando la CLAVE está, no cuando su valor es verdadero. La
    # diferencia la encontró esta misma guarda bajo la vista previa de certificación: `core_lineage` del registro
    # del tono es `runtime_tone_support.availability()`, que devuelve **`None`** cuando el linaje no tiene nada que
    # objetar y la razón cuando sí. Con la vista previa activa el núcleo candidato lee como certificado, el campo
    # vale `None` --que es un significado, no una ausencia-- y exigir un valor verdadero daba un eslabón roto donde
    # no lo había. El rompedor sigue mordiendo porque **quita la clave**, no porque la vacíe.
    como_llega = dict(registro or {})
    tiene = {name: name in como_llega for name in subject.provenance_fields}
    medido["carried"] = tiene
    medido["carried_with_a_value"] = {name: bool(como_llega.get(name)) for name in subject.provenance_fields}
    # Y se dice, en vez de esconderse, si la salida que el CONSUMIDOR recibe lleva o no el envoltorio: para dos de
    # los lectores la sesion lo quita y la procedencia la pone la celda del panel, que es lo que mide la sexta.
    consumida = probe.read(subject)
    medido["the_session_output_carries_the_envelope"] = bool(
        isinstance(consumida, Mapping) and any(name in consumida for name in subject.provenance_fields))
    faltan = sorted(name for name, ok in tiene.items() if not ok)
    if faltan:
        return _row(C3_PROCEDENCIA, BROKEN, medido,
                    f"el registro no lleva su origen dentro del dato: falta {', '.join(faltan)}. Un consumidor "
                    "podria leerlo como el observable vivo de un paciente sin leer antes lo que no es")
    return _row(C3_PROCEDENCIA, LINKED, medido, "se lee del registro que el lector entrega, no de su documentacion")


def _frontier_of_the_trace(trace: Mapping | None, medido: dict) -> dict:
    """La frontera concreta del mandato: con `NO_PROFILE` el registro no lleva NINGUN `MODEL_DERIVED`."""
    import clinical_trace as ct
    import clinical_trace_view as view
    cuenta: dict = {}
    for _path, item in ct._walk(dict(trace or {})):
        clase = item.get("provenance")
        cuenta[clase] = cuenta.get(clase, 0) + 1
    medido.update({"the_application_reads_with": getattr(view.PROFILE, "id", None),
                   "is_no_profile": view.PROFILE is ct.NO_PROFILE,
                   "by_provenance": dict(sorted(cuenta.items())),
                   "model_derived": int(cuenta.get(ct.MODEL_DERIVED, 0))})
    if not view.PROFILE is ct.NO_PROFILE:
        return _row(C3_PROCEDENCIA, BROKEN, medido, "la aplicacion ya no lee el registro con `NO_PROFILE`")
    if cuenta.get(ct.MODEL_DERIVED):
        return _row(C3_PROCEDENCIA, BROKEN, medido,
                    "la frontera se cruzo: el registro que la aplicacion lee lleva valores `MODEL_DERIVED`, que "
                    "pertenecen al entorno de desarrollo que declara el perfil y no a la pantalla de un residente")
    if not cuenta:
        return _row(C3_PROCEDENCIA, BROKEN, medido, "el registro no lleva ningun campo con procedencia")
    return _row(C3_PROCEDENCIA, LINKED, medido,
                "se cuentan las clases de procedencia de TODO el registro, no de un campo elegido")


def _provenance_of_the_point(probe: Probe, medido: dict) -> dict:
    """La procedencia del punto: la categoria que la frontera le asigna, leida de la frontera y no del nombre."""
    import runtime_shadow_families as fam
    identidad = probe.session.identity()
    punto = identidad.get("parameter_point")
    medido.update({"parameter_point": punto, "category": fam.categorise(punto),
                   "provenance_lines": len(identidad.get("parameter_provenance") or ())})
    if punto is None:
        return _row(C3_PROCEDENCIA, BROKEN, medido, "la sesion real no publica ningun punto")
    if fam.categorise(punto) == fam.UNCLASSIFIED:
        return _row(C3_PROCEDENCIA, BROKEN, medido,
                    "el punto que la sesion real usa no cae en ninguna de las cinco categorias de la frontera")
    if not identidad.get("parameter_provenance"):
        return _row(C3_PROCEDENCIA, BROKEN, medido, "el punto viaja sin decir de donde salen sus parametros")
    return _row(C3_PROCEDENCIA, LINKED, medido,
                "la categoria la decide `categorise`, que mide el VALOR, no la convencion del nombre")


def check_through_the_session(subject: Subject, probe: Probe) -> dict:
    """4 · Paso por la sesion: el valor atraviesa la sesion REAL, con las variables en el entorno del proceso."""
    medido: dict = {"flag": subject.flag, "session_method": subject.session_method}
    waived = _waived(subject, C4_SESION, medido)
    if waived is not None:
        return waived
    if subject.id == "management_trace":
        return _through_the_attempt(probe, medido)
    por_la_sesion = probe.read(subject)
    filas = _by_minute(subject, por_la_sesion)
    crudo = probe.raw(subject) if subject.shadow_attribute else None
    medido.update({"through_the_session": len(filas),
                   "from_the_shadow_attribute": None if crudo is None else len(_by_minute(subject, crudo))})
    if subject.session_method is None:
        return _row(C4_SESION, BROKEN, medido, "el sujeto no declara ningun metodo de sesion ni dispensa la cuarta")
    if subject.payload_key is not None and not filas:
        return _row(C4_SESION, BROKEN, medido,
                    "el valor no atraviesa la sesion: con las banderas en el entorno del PROCESO el metodo de "
                    "`LabSession` devuelve vacio")  # la forma exacta de TD-850
    if crudo is not None and medido["from_the_shadow_attribute"] != len(filas) and subject.payload_key is not None:
        return _row(C4_SESION, BROKEN, medido,
                    "la sesion y el atributo de la sombra no entregan las mismas lecturas: la sesion esta "
                    "perdiendo o inventando filas por el camino")
    medido["the_session_delivered_something"] = bool(por_la_sesion)
    # Una negativa VACIA no es una entrega; una negativa CON CONTENIDO si lo es, y la diferencia esta medida.
    # `source_control_effect` dice `THE_SOURCE_WAS_NEVER_CONTROLLED_IN_THIS_RUN` en una corrida sin hemostasia y
    # aun asi entrega sus 21 filas y los cinco desenlaces: eso es el estado honesto de esa corrida, no un eslabon
    # roto. Lo que se exige, entonces, es que los campos que el sujeto DECLARA hayan llegado.
    medido["the_declared_layer_refused"] = bool(isinstance(por_la_sesion, Mapping)
                                                and por_la_sesion.get("refused"))
    if not por_la_sesion:
        return _row(C4_SESION, BROKEN, medido,
                    "nada atraviesa la sesion real: el metodo no entrego nada con la bandera en el proceso")
    en_el_registro = tuple(field for field, home in subject.needs if home == RECORD)
    llegaron = tuple(field for field in en_el_registro
                     if isinstance(por_la_sesion, Mapping) and por_la_sesion.get(field) not in (None, {}, [], ""))
    medido["declared_fields_that_arrived"] = f"{len(llegaron)} de {len(en_el_registro)}"
    if en_el_registro and not llegaron:
        return _row(C4_SESION, BROKEN, medido,
                    f"el dato no atraviesa la sesion: de los campos que el sujeto declara no llego ninguno"
                    + (f", y la capa declarada rehuso ({por_la_sesion.get('refused')})"
                       if medido["the_declared_layer_refused"] else ""))
    return _row(C4_SESION, LINKED, medido,
                "la sesion se abrio con `monkeypatch.setenv`, no con un diccionario, porque la sombra lee las "
                "variables del proceso")


def _through_the_attempt(probe: Probe, medido: dict) -> dict:
    """La cuarta del Management Trace: el valor atraviesa un INTENTO almacenado de verdad, no un diccionario."""
    import clinical_trace as ct
    import clinical_trace_view as view
    registro = probe.trace_record()
    eventos = view.events_of(registro)
    leido = probe.trace()
    medido.update({"the_attempt_is_a_row_in_a_real_store": bool(registro.get("id")),
                   "events_in_the_stored_attempt": len(eventos),
                   "steps_read_from_it": len(leido.get("steps") or ()),
                   "reads_the_same_events": bool(leido) and ct.reads_the_same_events(leido, eventos),
                   "problems": ct.problems(leido) if leido else ["no se pudo leer"]})
    if not medido["the_attempt_is_a_row_in_a_real_store"]:
        return _row(C4_SESION, BROKEN, medido, "el intento no esta en ningun almacen real")
    if not eventos or not leido.get("steps"):
        return _row(C4_SESION, BROKEN, medido,
                    "el registro no atraviesa el intento almacenado: la pantalla recibiria un intento sin traza")
    if not medido["reads_the_same_events"]:
        return _row(C4_SESION, BROKEN, medido,
                    "lo que se lee NO son los eventos que el intento guarda: el registro habla de otro encuentro")
    if medido["problems"]:
        return _row(C4_SESION, BROKEN, medido, f"el registro leido del intento tiene problemas: {medido['problems']}")
    return _row(C4_SESION, LINKED, medido,
                "la sesion real de este sujeto es un INTENTO de una base de cuentas de verdad, guardado y releido")


def check_write(subject: Subject, probe: Probe) -> dict:
    """5 · Escritura: queda escrito, UNA VEZ, de forma idempotente, y el valor del lector esta dentro."""
    medido: dict = {"writer": subject.writer, "evidence_key": subject.evidence_key}
    waived = _waived(subject, C5_ESCRITURA, medido)
    if waived is not None:
        return waived
    if subject.writer == WRITER_TRACE_STORE:
        return _write_of_the_trace_store(subject, probe, medido)
    hechos = probe.lab_write()
    dentro = _in_the_dossier(subject, hechos["dossier"])
    medido.update({k: hechos[k] for k in ("first", "second", "files_this_dossier_added",
                                          "the_two_writes_name_the_same_file")})
    medido["value_in_the_written_evidence"] = dentro
    if not hechos["first"]["written"]:
        return _row(C5_ESCRITURA, BROKEN, medido, "la primera escritura no escribio nada")
    if hechos["second"]["written"] or not hechos["second"]["already_there"]:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    "la segunda escritura no es idempotente: el mismo expediente produjo una escritura nueva")
    if not hechos["second"]["same_content"] or not hechos["the_two_writes_name_the_same_file"]:
        return _row(C5_ESCRITURA, BROKEN, medido, "las dos escrituras del mismo expediente no son el mismo archivo")
    if hechos["files_this_dossier_added"] != 1:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    f"dos escrituras del mismo expediente anadieron {hechos['files_this_dossier_added']} archivos")
    if not dentro:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    f"lo que el lector produjo NO esta en la evidencia escrita bajo `{subject.evidence_key}`: "
                    "existe en memoria y no en lo que alguien abrira despues")
    return _row(C5_ESCRITURA, LINKED, medido,
                "se escribe DOS veces el mismo expediente en el almacen real y se cuentan los archivos que "
                "aparecieron; la escritura es crear-solo y compara bytes")


def _write_of_the_trace_store(subject: Subject, probe: Probe, medido: dict) -> dict:
    """La escritura del Management Trace: una representacion por intento y version, y pedirla otra vez no escribe."""
    import clinical_trace as ct
    hechos = probe.trace_write()
    guardado = dict(hechos["stored"])
    medido.update({k: hechos[k] for k in ("rows", "same_digest", "same_created_at", "events_digest", "supersedes")})
    medido["value_in_the_written_evidence"] = bool(guardado.get(subject.evidence_key))
    medido["the_key_is_derived_from_the_evidence"] = (
        guardado.get("events_digest") == ct.digest(ct._plain(
            __import__("clinical_trace_view").events_of(probe.trace_record()))))
    if hechos["rows"] != 1:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    f"pedir dos veces la representacion del mismo intento dejo {hechos['rows']} filas, no una")
    if not (hechos["same_digest"] and hechos["same_created_at"]):
        return _row(C5_ESCRITURA, BROKEN, medido,
                    "la segunda peticion no devolvio la representacion almacenada: no es idempotente")
    if not medido["value_in_the_written_evidence"]:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    f"lo escrito no lleva `{subject.evidence_key}`, que es lo que lo liga a su evidencia")
    if not medido["the_key_is_derived_from_the_evidence"]:
        return _row(C5_ESCRITURA, BROKEN, medido,
                    "lo escrito no esta ligado al digesto de los eventos del intento: una representacion suelta")
    return _row(C5_ESCRITURA, LINKED, medido,
                "se pide dos veces la representacion del MISMO intento en un almacen real y se cuentan las filas")


def check_on_screen(subject: Subject, probe: Probe) -> dict:
    """6 · Lectura en pantalla: la pantalla DIBUJA el valor y es ALCANZABLE desde la aplicacion. Dos medidas."""
    medido: dict = {"screen": subject.screen, "entry": subject.entry}
    waived = _waived(subject, C6_PANTALLA, medido)
    if waived is not None:
        return waived
    if not subject.screen:
        return _row(C6_PANTALLA, BROKEN, medido, "el sujeto no declara pantalla ni dispensa la sexta")
    modulo_ruta, funcion = subject.screen.split("::", 1)
    existe = (RAIZ / modulo_ruta).is_file()
    modulo = module_of(modulo_ruta)
    alcanzable = modulo in reaches(module_of(subject.entry))
    if subject.id == "management_trace":
        dibujado = draw_the_trace(probe.trace_record())
    else:
        dibujado = probe.drawn()
    marca = subject.screen_marker or ""
    medido.update({"screen_exists": existe, "reachable_from_the_entry": alcanzable,
                   "marker": marca, "marker_drawn": marca in dibujado, "characters_drawn": len(dibujado)})
    if not existe:
        return _row(C6_PANTALLA, BROKEN, medido, "la pantalla declarada no esta en el arbol")
    if not alcanzable:
        return _row(C6_PANTALLA, BROKEN, medido,
                    f"`{modulo_ruta}` EXISTE y NO es alcanzable desde `{subject.entry}`: es la forma de `TD-446`, "
                    "una pantalla probada que ninguna ruta de la aplicacion abre")
    if not medido["marker_drawn"]:
        return _row(C6_PANTALLA, BROKEN, medido,
                    f"la pantalla real se dibujo entera y no dibujo `{marca}`: el valor no llega a quien mira")
    return _row(C6_PANTALLA, LINKED, medido,
                "la pagina real se dibuja con un Streamlit que anota, y el alcance se mide por AST desde el punto "
                "de entrada de la aplicacion: existir y ser alcanzable se informan por separado")


#: La respuesta con la que la sonda cambia lo que el lector VIVO dice, para ver si la declaracion la sigue.
CHANGED_LIVE_READ = "PROBE_CHANGED_THE_LIVE_READ"


def check_authority_persists(subject: Subject, probe: Probe) -> dict:
    """7 · Persistencia de la autoridad: la declaracion se RE-DERIVA minuto a minuto, no se congela al abrir."""
    medido: dict = {"authority_reader": subject.authority_reader, "live_reader": subject.authority_live}
    waived = _waived(subject, C7_AUTORIDAD, medido)
    if waived is not None:
        if subject.id == "management_trace":
            texto = json.dumps(probe.trace(), default=str).lower()
            waived["evidence"]["names_a_runtime_authority"] = any(
                word in texto for word in ("runtime_authority", "common_core_runtime_authority"))
        return waived
    if not subject.authority_reader or not subject.authority_live:
        return _row(C7_AUTORIDAD, BROKEN, medido, "el sujeto no declara ni lector de autoridad ni dispensa")
    ruta, funcion = subject.authority_reader.split("::", 1)
    vivo = subject.authority_live.rsplit(".", 1)[-1]
    estructura = calls_in(ruta, funcion, (vivo,))
    medido["ast"] = estructura
    if not estructura.get("found") or estructura.get("missing"):
        return _row(C7_AUTORIDAD, BROKEN, medido,
                    f"`{subject.authority_reader}` no consulta `{vivo}` dentro de su propio cuerpo: la "
                    "declaracion de autoridad podria venir de una lectura hecha al abrir")
    antes = probe.session.identity()
    medido["at_the_opening"] = {"status": antes.get("core_certification_status"),
                                "runtime_authority": antes.get("runtime_authority"),
                                "common_core_runtime_authority": antes.get("common_core_runtime_authority")}
    # La mitad de CONDUCTA: se cambia lo que el lector VIVO responde y se mira si la declaracion lo sigue en el
    # minuto siguiente. Va en un `context()` propio, nunca con `undo()`: un `undo()` global deshace tambien las
    # variables de entorno de la sesion, y entonces lo que fallaria despues seria la sonda, no el eslabon.
    import importlib
    modulo_nombre, nombre = subject.authority_live.rsplit(".", 1)
    modulo = importlib.import_module(modulo_nombre)
    original = getattr(modulo, nombre)
    import pytest as _pytest
    with _pytest.MonkeyPatch.context() as parche:
        parche.setattr(modulo, nombre,
                       lambda version_id: {**dict(original(version_id)), "status": CHANGED_LIVE_READ})
        probe.session.order("reassess the patient")
        despues = probe.session.identity()
    medido["after_changing_the_live_read"] = despues.get("core_certification_status")
    medido["the_statement_followed"] = despues.get("core_certification_status") == CHANGED_LIVE_READ
    restaurado = probe.session.identity()
    medido["and_it_went_back_when_the_live_read_did"] = (
        restaurado.get("core_certification_status") == antes.get("core_certification_status"))
    if not medido["the_statement_followed"]:
        return _row(C7_AUTORIDAD, BROKEN, medido,
                    "se cambio lo que el lector vivo responde y la declaracion de autoridad NO lo siguio: "
                    "esta congelada en la apertura, que es lo que el mandato prohibe")
    if not medido["and_it_went_back_when_the_live_read_did"]:
        return _row(C7_AUTORIDAD, BROKEN, medido,
                    "la declaracion no volvio a lo que el lector vivo dice: quedo pegada al cambio de la sonda")
    # Y lo que no cambia en ningun minuto: la autoridad del nucleo comun sigue apagada.
    por_minuto = []
    for _ in range(2):
        actual = probe.session.identity()
        por_minuto.append(bool(actual.get("common_core_runtime_authority")))
    medido["common_core_runtime_authority_at_every_read"] = por_minuto
    if any(por_minuto):
        return _row(C7_AUTORIDAD, BROKEN, medido, "la autoridad del nucleo comun no esta apagada en algun minuto")
    return _row(C7_AUTORIDAD, LINKED, medido,
                "dos medidas: por AST que el lector vivo se consulta en el cuerpo de la funcion por minuto, y por "
                "conducta cambiando lo que ese lector responde entre dos minutos")


# -- 8 · la sustitucion efectiva -------------------------------------------------------------------------------
#: Lo que la octava exige del recorrido, cada condicion con su nombre. Una que falle NOMBRA cual es.
C8_CONDITIONS = (
    "the_layer_is_installed_on_every_turn",
    "not_one_legacy_write_of_the_domain_lands",
    "every_refused_write_comes_from_the_legacy_engine",
    "the_overwrite_mechanism_stops_firing",
    "the_resident_sees_the_same_patient",
    "the_value_on_the_screen_is_the_core_s_written_candidate",
    "with_the_core_unable_to_write_the_value_does_not_appear",
)

#: Las banderas del laboratorio que la octava quita de su propio proceso antes de abrir la pagina con autoridad: el
#: laboratorio se niega a correr en un proceso que nombre una bandera de autoridad, asi que las dos no conviven.
_LAB_FLAGS_THE_EIGHTH_TAKES_OUT = ("MRS_CANDIDATE_LAB", "MRS_CANDIDATE_LAB_STORE") + READER_FLAGS


def _why_the_lab_cannot_measure_the_eighth() -> dict:
    """La razon de la dispensa de la octava, MEDIDA: el laboratorio se niega con una bandera de autoridad delante."""
    try:
        import runtime_authority as ra
        from candidate_lab import session as lab
        entorno = {**BASE_ENV, ra.AUTHORITY_FLAG: ra.MODE_LIMITED_COMMON_AUTHORITY}
        decision = lab.decide(entorno)
        problemas = [str(item) for item in (decision.get("problems") or ())]
        return {"the_lab_refuses_a_process_that_names_an_authority_flag":
                    any("authority" in text.lower() for text in problemas) or not decision.get("requested"),
                "lab_problems": problemas[:4],
                "registered_authority_domains": sorted(
                    [list(spec.fields) for spec in ra.AUTHORITY_DOMAINS.values()]),
                "live_authority_domains": sorted(
                    [list(spec.fields) for spec in ra.AUTHORITY_DOMAINS.values() if spec.live])}
    except Exception as error:                                       # pragma: no cover
        return {"could_not_measure": f"{type(error).__name__}: {error}"}


def check_substitution(subject: Subject, probe: Probe) -> dict:
    """8 · Sustitucion efectiva: el mecanismo heredado dejo de GOBERNAR el dominio transferido.

    No basta con que el nucleo escriba: hay que demostrar que el heredado dejo de hacerlo. Por eso esta comprobacion
    no mira un registro --mira un RECORRIDO COMPLETO por las pantallas reales, con la capa y sin ella, y un control
    negativo con el nucleo impedido de escribir--. Es la unica de las ocho que corre su propia sesion: la del
    laboratorio no sirve, porque el laboratorio se niega a correr en un proceso que nombre una bandera de autoridad.
    """
    medido: dict = {"transferred_domain": list(subject.transferred_domain), "flag": subject.flag}
    waived = _waived(subject, C8_SUSTITUCION, medido)
    if waived is not None:
        waived["evidence"].update(_why_the_lab_cannot_measure_the_eighth())
        return waived
    if not subject.transferred_domain:
        return _row(C8_SUSTITUCION, BROKEN, medido,
                    "el sujeto no declara dominio transferido y tampoco dispensa la octava")
    import pytest as _pytest
    import tempfile
    import test_effective_substitution_analysis as esa
    faltan, resumen, control = [], {}, {}
    with tempfile.TemporaryDirectory(prefix="eighth-check-") as carpeta:
        with _pytest.MonkeyPatch.context() as parche:
            # La pagina con autoridad y el laboratorio no conviven en un proceso: las banderas del laboratorio salen
            # aqui, dentro de este contexto, y vuelven al terminar. La sonda del laboratorio no se toca.
            for nombre in _LAB_FLAGS_THE_EIGHTH_TAKES_OUT:
                parche.delenv(nombre, raising=False)
            comparado = esa.comparison(parche, pathlib.Path(carpeta) / "comparison",
                                       case=esa.CASES[0])
            control = esa.negative_control(parche, pathlib.Path(carpeta) / "control", case=esa.CASES[0])
    resumen = esa.summary(comparado)
    encendido = comparado["runs"]["substitute"]
    rechazos = esa.refusal_rows(encendido)
    informes = [step["report"] for step in encendido["trail"][1:] if step.get("report")]
    sitios = sorted({str(row["written_from"]).rsplit(":", 1)[0] for row in rechazos})
    gobernados = [step for step in encendido["trail"][1:]
                  if (step.get("report") or {}).get("verdict") == "CORE_GOVERNED"]

    medido.update({"summary": resumen, "refused_writes": len(rechazos), "refusal_sites": sitios,
                   "turns_covered": len(informes), "turns_in_the_walk": len(encendido["trail"]) - 1,
                   "verdicts": esa.verdicts(encendido), "committed": encendido["committed"],
                   "halted": encendido["halted"],
                   "negative_control": {name: {k: v for k, v in arm.items() if k != "counters"}
                                        for name, arm in control["arms"].items()},
                   "conditions": list(C8_CONDITIONS)})

    if len(informes) != len(encendido["trail"]) - 1:
        faltan.append("the_layer_is_installed_on_every_turn")
    if not rechazos:
        faltan.append("not_one_legacy_write_of_the_domain_lands")
    if sitios != ["family_engine.py::_surface"]:
        faltan.append("every_refused_write_comes_from_the_legacy_engine")
    if not (resumen["authority_reassertions_off"] >= 1 and resumen["authority_reassertions_on"] == 0):
        faltan.append("the_overwrite_mechanism_stops_firing")
    if not (comparado["same_points"]["substitute"] and comparado["same_committed"]["substitute"]):
        faltan.append("the_resident_sees_the_same_patient")
    # Y la pantalla: el numero del nucleo LLEGA a lo que el residente lee, y no vuelve a ser sobrescrito. La medida
    # la toma `comparison` con el `at` vivo; aqui solo se lee, porque el `at` no sobrevive a la serializacion.
    medido["on_the_screen"] = {"looked_for": comparado["point_on_the_screen"]["substitute"]["looked_for"],
                               "found_with_the_layer": comparado["point_on_the_screen"]["substitute"]["found"],
                               "found_without_it": comparado["point_on_the_screen"]["off"]["found"],
                               "core_governed_turns": len(gobernados)}
    if not (medido["on_the_screen"]["found_with_the_layer"] and len(gobernados) >= 3):
        faltan.append("the_value_on_the_screen_is_the_core_s_written_candidate")
    if not control["the_control_distinguishes"]:
        faltan.append("with_the_core_unable_to_write_the_value_does_not_appear")

    medido["missing"] = faltan
    if faltan:
        return _row(C8_SUSTITUCION, BROKEN, medido,
                    "el mecanismo heredado SIGUE gobernando el dominio transferido: " + ", ".join(faltan))
    return _row(C8_SUSTITUCION, LINKED, medido,
                "un recorrido completo por las pantallas reales con la capa y sin ella, mas un control negativo con "
                "el nucleo impedido de escribir: ni una escritura heredada del dominio aterriza, la sobrescritura "
                "deja de dispararse, el residente ve el mismo paciente y sin el nucleo el valor no aparece")


CHECKERS: dict = {
    C1_EXISTE: check_exists,
    C2_DATO: check_data_available,
    C3_PROCEDENCIA: check_provenance,
    C4_SESION: check_through_the_session,
    C5_ESCRITURA: check_write,
    C6_PANTALLA: check_on_screen,
    C7_AUTORIDAD: check_authority_persists,
    C8_SUSTITUCION: check_substitution,
}


# =================================================================================================================
# 6 · utilidades que las comprobaciones comparten
# =================================================================================================================
def _by_minute(subject: Subject, salida: Any) -> dict:
    """Las lecturas por minuto de lo que un sujeto entrega, cualquiera que sea la clave bajo la que viajen."""
    if salida is None:
        return {}
    if isinstance(salida, Mapping):
        if subject.payload_key and subject.payload_key in salida:
            dato = salida.get(subject.payload_key)
            if isinstance(dato, Mapping):
                return {int(k): v for k, v in dato.items()}
            return {i: v for i, v in enumerate(dato or ())}
        if all(isinstance(k, int) or str(k).lstrip("-").isdigit() for k in salida):
            return {int(k): v for k, v in salida.items()}
    return {}


def _in_the_dossier(subject: Subject, dossier: Mapping) -> bool:
    """Si lo que el lector produjo esta dentro del expediente, por la ruta que el sujeto declara."""
    ruta = subject.evidence_key
    if not ruta:
        return False
    if "minutes[]." in ruta:
        _, resto = ruta.split("minutes[].", 1)
        clave = resto.split(".")[-1]
        for minuto in dossier.get("minutes") or ():
            celdas = (minuto.get("panel") or {}).get("cells") or ()
            if any(celda.get("key") == clave and celda.get("value") is not None for celda in celdas):
                return True
        return False
    actual: Any = dossier
    for parte in ruta.split("."):
        if not isinstance(actual, Mapping):
            return False
        actual = actual.get(parte)
    return actual is not None and actual != {} and actual != []


def run(subject: Subject, probe: Probe, *, checks: Sequence[str] = COMPROBACIONES) -> dict:
    """Las siete comprobaciones de un sujeto, en una estructura. No lanza: informa."""
    filas = []
    for name in checks:
        funcion = CHECKERS[name]
        try:
            filas.append(funcion(subject, probe))
        except Exception as error:                                   # una comprobacion que revienta es un problema
            filas.append(_row(name, BROKEN, {"exception": f"{type(error).__name__}: {error}"},
                              "la comprobacion no pudo correr, y eso cuenta como eslabon roto"))
    return {"subject": subject.id, "kind": subject.kind, "what": subject.what,
            "rows": {fila["check"]: fila for fila in filas},
            "linked": sorted(f["check"] for f in filas if f["verdict"] == LINKED),
            "broken": sorted(f["check"] for f in filas if f["verdict"] == BROKEN),
            "waived": sorted(f["check"] for f in filas if f["verdict"] == WAIVED)}


def problems(report: Mapping) -> list:
    """Los eslabones rotos de un informe, cada uno NOMBRANDO su sujeto y su comprobacion. Vacio = integrado."""
    salida = []
    for name, fila in sorted(dict(report.get("rows") or {}).items()):
        if fila.get("verdict") == BROKEN:
            salida.append(f"{ROTO} {report.get('subject')}::{name} — {fila.get('how')}")
    return salida


# =================================================================================================================
# 7 · los rompedores: la OTRA direccion, que es la que prueba que la guarda sabe hablar
# =================================================================================================================
class _Hiding:
    """La sombra real con UN atributo escondido. El defecto de `TD-850`, puesto a proposito."""

    def __init__(self, shadow: Any, attribute: str):
        self._shadow, self._hidden = shadow, str(attribute)

    def __getattr__(self, name: str) -> Any:
        if name == self._hidden:
            raise AttributeError(name)
        return getattr(self._shadow, name)


class _Stripping:
    """La sombra real con UN lector que entrega el dato SIN su procedencia."""

    def __init__(self, shadow: Any, attribute: str, fields: Sequence[str]):
        self._shadow, self._name, self._fields = shadow, str(attribute), tuple(fields)

    def __getattr__(self, name: str) -> Any:
        if name == self._name:
            real = getattr(self._shadow, self._name)

            def sin_procedencia(*a, **k):
                salida = dict(real(*a, **k) or {})
                for field in self._fields:
                    salida.pop(field, None)
                return salida
            return sin_procedencia
        return getattr(self._shadow, name)




class CachingAuthority:
    """Un lector de autoridad que consulta el estado vivo UNA VEZ, al abrir, y luego repite la respuesta.

    Es el rompedor de la septima, y se declara aqui porque **no existe en el arbol**: la unica forma de demostrar
    que la guarda distingue «releido en cada minuto» de «congelado en la apertura» es tener las dos cosas delante.
    """

    def __init__(self, live: Callable[..., Mapping]):
        self._live, self._cached = live, None

    def __call__(self, shadow: Any) -> dict:
        if self._cached is None:
            self._cached = dict(self._live(shadow))
        return dict(self._cached)


#: La pantalla real que el arbol tiene y que la aplicacion **no** alcanza. No es un invento: su propio modulo dice
#: «`app.py` no lo importa, ninguna pantalla lo alcanza», y eso es lo que convierte a este rompedor en una medida
#: y no en una suposicion.
UNREACHABLE_SCREEN = "candidate_lab/launch.py::main"
#: Y una funcion real del arbol que NO consulta el lector vivo de la autoridad: el rompedor estructural de la
#: septima. Tambien es real, y por eso vale: construye el panel y no mira ningun registro de linaje.
AUTHORITY_READER_THAT_DOES_NOT_LOOK = "candidate_lab/bedside.py::panel"


@dataclasses.dataclass(frozen=True)
class Broken:
    """Un eslabon roto a proposito: como se rompio, con que sonda y que sujeto, y que tiene que decir la guarda."""

    how: str
    probe: Probe
    subject: Subject
    expected_in_the_reason: str
    patch: tuple = ()          # (modulo, nombre, valor) que el llamador aplica con su propio `monkeypatch`


def breaker_of(check: str, subject: Subject, probe: Probe) -> Broken:
    """La forma declarada de romper el eslabon de `check` para `subject`. Es la OTRA direccion de la guarda.

    Cada rompedor quita **un** eslabon y deja los demas en pie, y ninguno toca un global de forma permanente: lo
    que haya que sustituir va en `patch`, para que el llamador lo ponga en su propio `monkeypatch` y se deshaga al
    terminar la prueba.

    LA PRIMERA Y LA CUARTA COMPARTEN ROTURA, y se dice en vez de disimularse: el eslabon que falta es el mismo --el
    atributo que el consumidor pide por nombre no esta-- y lo que cambia es lo que cada comprobacion ve de el. Esa
    coincidencia **es** `TD-850`: el atributo no estaba, y la sesion caia a vacio en silencio.
    """
    atributo = subject.shadow_attribute or "una_lectura_que_no_existe"
    enc = getattr(probe.session, "enc", None) if probe is not None else None
    if check == C1_EXISTE:
        return Broken("el atributo que el consumidor pide por nombre NO existe en la sombra",
                      probe, subject, "NO publica",
                      patch=(enc, "shadow", _Hiding(probe.shadow, atributo)))
    if check == C2_DATO:
        # La casa declarada es la equivocada. Para un campo que vive en el registro o en el payload, la casa
        # equivocada es el canal de estado: ahi no esta ninguno de los dos, y por eso sirve de rotura.
        roto = dataclasses.replace(subject, needs=tuple(
            (field, CHANNELS if home != CHANNELS else DERIVED) for field, home in subject.needs))
        return Broken("la casa declarada del dato es la equivocada (un DERIVADO buscado entre los canales)",
                      probe, roto, "no esta donde el lector lo busca")
    if check == C3_PROCEDENCIA:
        if subject.id == "management_trace":
            import clinical_trace_example as example
            import clinical_trace_view as view
            return Broken("la aplicacion deja de leer el registro con `NO_PROFILE`", probe, subject,
                          "ya no lee el registro con `NO_PROFILE`",
                          patch=(view, "PROFILE", example.profile()))
        if subject.id == "adapter_point":
            import candidate_lab.identity as identity_module
            real = identity_module.candidate
            return Broken("el punto que la sesion publica no cae en ninguna de las cinco categorias",
                          probe, subject, "no cae en ninguna de las cinco categorias",
                          patch=(identity_module, "candidate",
                                 lambda shadow: {**dict(real(shadow)), "parameter_point": "un_nombre_que_nadie_declaro"}))
        return Broken("el registro llega sin los campos que llevan su origen", probe,
                      dataclasses.replace(subject, provenance_reading=None), "no lleva su origen",
                      patch=(enc, "shadow", _Stripping(probe.shadow, atributo, subject.provenance_fields)))
    if check == C4_SESION:
        if subject.id == "management_trace":
            import clinical_trace_view as view
            return Broken("el intento almacenado deja de llevar sus propios eventos", probe, subject,
                          "no atraviesa el intento almacenado", patch=(view, "events_of", lambda record: []))
        if subject.id == "adapter_point":
            import candidate_lab.identity as identity_module
            return Broken("la sesion deja de publicar su identidad, asi que el punto no atraviesa nada",
                          probe, subject, "atraviesa la sesion",
                          patch=(identity_module, "candidate", lambda shadow: {}))
        return Broken("la capa declarada no publica el lector, asi que nada atraviesa la sesion", probe, subject,
                      "atraviesa la sesion", patch=(enc, "shadow", _Hiding(probe.shadow, atributo)))
    if check == C5_ESCRITURA:
        roto = dataclasses.replace(subject, evidence_key="una_clave_que_el_expediente_no_tiene")
        esperado = ("no lleva `una_clave_que_el_expediente_no_tiene`" if subject.writer == WRITER_TRACE_STORE
                    else "NO esta en la evidencia escrita")
        return Broken("lo que el lector produjo no esta en la evidencia escrita", probe, roto, esperado)
    if check == C6_PANTALLA:
        roto = dataclasses.replace(subject, screen=UNREACHABLE_SCREEN)
        return Broken("la pantalla existe y la aplicacion no la alcanza", probe, roto, "NO es alcanzable")
    if check == C7_AUTORIDAD:
        import candidate_lab.identity as identity_module
        return Broken("la declaracion de autoridad se lee UNA VEZ, al abrir, y luego se repite",
                      probe, subject, "NO lo siguio",
                      patch=(identity_module, "candidate", CachingAuthority(identity_module.candidate)))
    if check == C8_SUSTITUCION:
        # El rompedor de la octava NO hay que inventarlo: es el arbol por omision. Con la capa apagada, la autoridad
        # vuelve a escribir ENCIMA del refresco del motor y la octava tiene que decirlo. El recorrido se acorta a dos
        # pasos porque lo que se mide es que la guarda hable, no cuantas veces.
        import substitution_site as substitution
        return Broken("la capa de sustitucion esta apagada, que es el arbol por omision: la autoridad vuelve a "
                      "escribir encima en vez de sustituir",
                      probe, dataclasses.replace(subject, substitution_steps=2), "SIGUE gobernando",
                      patch=(substitution, "mode", lambda environ=None: substitution.MODE_OFF))
    raise KeyError(check)


def structural_breaker_of(subject: Subject) -> Broken:
    """El rompedor ESTRUCTURAL de la septima: una funcion real que no consulta el lector vivo en su cuerpo."""
    return Broken("la funcion por minuto no consulta el lector vivo dentro de su propio cuerpo", None,
                  dataclasses.replace(subject, authority_reader=AUTHORITY_READER_THAT_DOES_NOT_LOOK),
                  "no consulta")


# =================================================================================================================
# 8 · el censo: todo lector que la sesion pide por nombre tiene que estar declarado
# =================================================================================================================
#: Los modulos del laboratorio que piden lectores a la sombra. Se nombran uno a uno, no con comodin: `candidate_lab/`
#: es donde la lectura se ha estado mudando y un comodin absorberia un consumidor nuevo en silencio.
CONSUMERS = ("candidate_lab/session.py",)
#: El nombre del atributo por el que una expresion deja de ser «cualquier objeto» y pasa a ser la sombra.
SHADOW_ATTRIBUTE = "shadow"


def _shadow_names(path: str) -> tuple:
    """Los atributos que `path` pide POR NOMBRE a la **sombra**, por AST, resolviendo el receptor.

    Deliberadamente **estrecho**: no es «todo `getattr` de tres argumentos» --esa prohibicion demasiado ancha ya
    tapo dos defectos reales en este repositorio-- sino solo los `getattr` cuyo receptor se puede demostrar que es
    la sesion de sombra: o la expresion termina en `.shadow`, o es un nombre local al que se le asigno antes una
    expresion que termina en `.shadow` (que es el segundo patron que el laboratorio usa de verdad).
    """
    archivo = RAIZ / str(path)
    if not archivo.is_file():
        return ()
    tree = ast.parse(archivo.read_text(encoding="utf-8", errors="replace"))

    def es_la_sombra(node: Any, locales: Mapping) -> bool:
        if isinstance(node, ast.Attribute) and node.attr == SHADOW_ATTRIBUTE:
            return True
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr"
                and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
                and node.args[1].value == SHADOW_ATTRIBUTE):
            return True
        return isinstance(node, ast.Name) and bool(locales.get(node.id))

    salida: set = set()
    for funcion in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        # Un nombre local es «la sombra» si ALGUNA asignacion suya en esta funcion lo es. Se declara por que:
        # el laboratorio usa de verdad el patron `lector = getattr(getattr(self, "enc", None), "shadow", None)` y
        # luego `lector = getattr(lector, "<nombre>", None)`, de modo que la SEGUNDA asignacion sobreescribe la
        # primera. Con la regla estricta --«el valor actual del nombre»-- los tres lectores que entraron con P13 y
        # P14 no se veian, medido: el censo daba 6 nombres y le faltaban `perfusion_labels_witness`,
        # `consciousness_word_witness` y `tone_support_witness`, que son justo los que `TD-850` y `TD-910` trajeron.
        locales: dict = {}
        for stmt in ast.walk(funcion):
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                nombre_local = stmt.targets[0].id
                locales[nombre_local] = bool(locales.get(nombre_local)) or es_la_sombra(stmt.value, locales)
        for stmt in ast.walk(funcion):
            if (isinstance(stmt, ast.Call) and isinstance(stmt.func, ast.Name) and stmt.func.id == "getattr"
                    and len(stmt.args) >= 2 and isinstance(stmt.args[1], ast.Constant)
                    and isinstance(stmt.args[1].value, str)
                    and stmt.args[1].value != SHADOW_ATTRIBUTE
                    and es_la_sombra(stmt.args[0], locales)):
                salida.add(stmt.args[1].value)
    return tuple(sorted(salida))


#: Lo que el laboratorio pide a la sombra y **no es una lectura**: un MANGO, con su razon. La razon se mide
#: (`handle_problems`): un mango no es invocable como lector, o no entrega ningun registro con su procedencia.
HANDLES = (
    ("runner", "es el objeto que corre el nucleo, no un dato: de el cuelgan los observables derivados y la "
               "primitiva de repeticion, y lo que se comprueba de el es que la sesion se niegue a abrir sin el"),
)

UNDECLARED_READER = "READER_ASKED_OF_THE_SHADOW_AND_NOT_DECLARED_IN_SUBJECTS"
DECLARED_BUT_NOT_ASKED = "DECLARED_IN_SUBJECTS_AND_NOT_ASKED_OF_THE_SHADOW"


def census_of_the_readers() -> dict:
    """Las DOS direcciones entre lo que el laboratorio pide a la sombra y lo que esta capa declara.

    Es lo que `TD-850` dejo abierto con estas palabras: «una guarda que exija que todo lector declarado en la
    sesion del laboratorio exista en la sesion de sombra es decision arquitectonica pendiente». Aqui esta, y con
    las dos direcciones: un lector nuevo que nadie declare pone la guarda roja, y una declaracion que ya no
    corresponda a ningun sitio de la fuente tambien.
    """
    pedidos: dict = {}
    for consumer in CONSUMERS:
        for nombre in _shadow_names(consumer):
            pedidos.setdefault(nombre, []).append(consumer)
    declarados = {subject.shadow_attribute for subject in SUBJECTS if subject.shadow_attribute}
    problemas = [f"{UNDECLARED_READER} {nombre} (pedido en {', '.join(donde)})"
                 for nombre, donde in sorted(pedidos.items())
                 if nombre not in declarados and nombre not in dict(HANDLES)]
    problemas += [f"{DECLARED_BUT_NOT_ASKED} {nombre}" for nombre in sorted(declarados - set(pedidos))]
    return {"asked_of_the_shadow": {k: tuple(v) for k, v in sorted(pedidos.items())},
            "declared_in_subjects": tuple(sorted(declarados)),
            "handles": dict(HANDLES),
            "problems": problemas,
            "what_this_does_not_see": (
                "un consumidor NUEVO en otro modulo de `candidate_lab/`: `CONSUMERS` se nombra uno a uno, no con "
                "comodin, y ampliarlo es una decision aparte. Lo que esto SI ve es el caso de `TD-850`: un lector "
                "nuevo pedido por nombre en `candidate_lab/session.py` y no declarado aqui")}


def handle_problems(probe: Probe) -> list:
    """Si la razon declarada de cada MANGO es cierta: no entrega un registro con procedencia, asi que no es lector.

    Una dispensa que nadie mide es una excusa. Esto la mide: un mango que empezara a entregar un registro con su
    propia procedencia **es** un lector y tiene que declararse como sujeto.
    """
    salida = []
    for nombre, razon in HANDLES:
        valor = getattr(probe.shadow, nombre, None)
        if valor is None:
            salida.append(f"{DISPENSA_FALSA} {nombre}: la sombra no lo publica, asi que la razon no se sostiene")
            continue
        if callable(valor):
            try:
                entregado = valor()
            except Exception:
                entregado = None
            if isinstance(entregado, Mapping) and entregado.get("record_type"):
                salida.append(f"{DISPENSA_FALSA} {nombre}: entrega un registro con `record_type`, o sea un dato "
                              f"con procedencia; eso es un LECTOR y hay que declararlo ({razon})")
    return salida


def waiver_problems(probe: Probe) -> list:
    """Las dispensas cuya razon declarada **no** se cumple al medirla. Una dispensa nunca cuenta como enlazada."""
    salida = []
    for subject in SUBJECTS:
        for check, razon in subject.waivers:
            if check == C1_EXISTE and subject.shadow_attribute:
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: dispensa la existencia y SI declara un "
                              f"atributo de la sombra ({subject.shadow_attribute})")
            if check == C6_PANTALLA and subject.screen:
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: dispensa la pantalla y SI declara una")
            if check == C7_AUTORIDAD and (subject.authority_reader or subject.authority_live):
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: dispensa la autoridad y SI declara lector")
            if check == C3_PROCEDENCIA and subject.provenance_fields:
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: dispensa la procedencia y SI declara "
                              f"campos que la llevan")
            if check == C8_SUSTITUCION and subject.transferred_domain:
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: dispensa la sustitucion y SI declara un "
                              f"dominio transferido ({list(subject.transferred_domain)})")
            if not str(razon).strip():
                salida.append(f"{DISPENSA_FALSA} {subject.id}::{check}: la dispensa no da ninguna razon")
    # La otra mitad de la dispensa de la octava: un sujeto que declara un dominio transferido NO puede dispensarla,
    # y ademas la razon que todos los demas dan se mide de verdad --el laboratorio se niega con una bandera de
    # autoridad delante, y ninguno de ellos declara un dominio--.
    for subject in SUBJECTS:
        if subject.transferred_domain and subject.waiver_of(C8_SUSTITUCION) is not None:
            salida.append(f"{DISPENSA_FALSA} {subject.id}::{C8_SUSTITUCION}: declara dominio transferido y dispensa")
    medido_lab = _why_the_lab_cannot_measure_the_eighth()
    if not medido_lab.get("the_lab_refuses_a_process_that_names_an_authority_flag"):
        salida.append(f"{DISPENSA_FALSA} (todos)::{C8_SUSTITUCION}: la razon declarada dice que el laboratorio se "
                      f"niega con una bandera de autoridad, y medido NO se niega: {medido_lab}")
    # Y la razon concreta del Management Trace: que de verdad no nombre ninguna autoridad.
    texto = json.dumps(probe.trace(), default=str).lower()
    if any(word in texto for word in ("common_core_runtime_authority", "runtime_authority")):
        salida.append(f"{DISPENSA_FALSA} management_trace::{C7_AUTORIDAD}: su registro SI nombra una autoridad")
    return salida


# =================================================================================================================
# 9 · lo medido, en una estructura
# =================================================================================================================
def measured(probe: Probe) -> dict:
    """Las siete comprobaciones de todos los sujetos declarados, sobre UNA sesion real."""
    informes = {subject.id: run(subject, probe) for subject in SUBJECTS}
    return {"schema": "real_session_integration_v1", "case_id": CASE,
            "checks": list(COMPROBACIONES), "subjects": len(SUBJECTS),
            "reports": informes,
            "broken": sorted(problem for informe in informes.values() for problem in problems(informe)),
            "crossings": sum(len(informe["rows"]) for informe in informes.values()),
            "linked": sum(len(informe["linked"]) for informe in informes.values()),
            "waived": sum(len(informe["waived"]) for informe in informes.values()),
            "census": census_of_the_readers(),
            "handle_problems": handle_problems(probe),
            "waiver_problems": waiver_problems(probe),
            "what_this_does_not_prove": QUE_NO_DEMUESTRA}
