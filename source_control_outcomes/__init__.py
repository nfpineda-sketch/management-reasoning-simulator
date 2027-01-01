"""C-D6 / C-D17: los CINCO DESENLACES del control definitivo de la fuente, en una capa que se puede importar.

QUÉ PROBLEMA CIERRA, y es el que su propia medición dejó escrito. `docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §6
declara el siguiente entregable ejecutable de esta línea: *«Mover el calendario de los cinco desenlaces del arnés a
una capa importable (fuera de `clinical_core/`, como `runtime_tone_support.py` o la vía ácido-base de P13-01), para
que el laboratorio lo lea por atributo con su bandera y su clase de procedencia. Es la misma forma que ya funcionó
con el gas y no requiere ninguna decisión clínica: las fracciones están declaradas.»* Y dice por qué no se hizo
entonces: el cierre estaba dentro de un candidato en certificación. Ese motivo ya no rige.

LO QUE ESTO CORRIGE, MEDIDO. `candidate_lab/source_effect.py` declara que cuatro de los cinco desenlaces «no tienen
observable que el laboratorio pueda mostrar», y da dos razones distintas en dos sitios: el módulo del laboratorio
dice que hace falta una revisión docente, y la medición de la fase 13 dice que **lo que separa los cuatro del
laboratorio no es la física ni una magnitud por elegir: es la ubicación**. Las dos no pueden ser la razón operante a
la vez. Esta capa resuelve la segunda —la ubicación— y **deja intacta** la primera: que exista una capa importable
no es una revisión docente, y el laboratorio sigue sin mostrar los cuatro hasta que alguien lo decida.

UNA SOLA DECLARACIÓN. Los cinco desenlaces se declaran **aquí y sólo aquí**. `test_gi_source_control_stages.OUTCOMES`
y `test_gi_source_control_closure.declaration` pasan a **leer** de esta capa, de modo que no haya dos tablas de lo
mismo que puedan separarse. Ningún número cambia de valor al mudarse: `test_gi_source_control_outcomes.py` compara
las cifras contra las que los dos arneses publicaban, una por una.

NINGUNA PROBABILIDAD UNIVERSAL DE ÉXITO, que es una prohibición explícita del mandato. Un desenlace es **del
escenario**: se nombra, y entonces su calendario rige. No hay ninguna tasa de éxito, ningún sorteo, ninguna semilla y
ninguna distribución en esta capa, y `no_probability_problems()` lo comprueba sobre la propia fuente por AST. Un
escenario declarado como hemostasia completa representa el cese de la pérdida correspondiente —la fracción residual
que la familia ya declara— y nada más.

CONTROLAR LA FUENTE NO ES REPONER EL VOLUMEN NI RECUPERAR LA PERFUSIÓN. La capa sólo dice **qué fracción de la
pérdida rige en cada minuto**. No toca el volumen, la presión, el relleno capilar, el lactato ni la consciencia: lo
que el paciente haga después es fisiología, y se lee por separado. `WHAT_AN_OUTCOME_IS_NOT` lo dice dentro del dato.

QUÉ NO HACE. No importa nada del repositorio —ni `clinical_core`, ni la capa sombra, ni la aplicación—, igual que
`laboratory_site` y `perfusion_view`: sólo `typing` y `types`. No corre fisiología, no construye contribuidores, no
elige ni calibra ninguna magnitud, no escribe en ningún estado, no amplía ninguna autoridad y no cambia lo que ve el
residente. No está detrás de la compuerta: **nombra** la compuerta (`GATE`) para que quien la use la lea de un solo
sitio, y `authority_problems()` nunca está vacía.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

MODULE_VERSION = "C-D6-OUTCOMES-1"
STUDY_ID = "GI_SOURCE_CONTROL_OUTCOMES_V1"
#: La compuerta del estudio, nombrada aquí para que el arnés, el laboratorio y cualquier lector la lean de un sitio.
#: Esta capa **no** la evalúa: leer una variable del operador es de quien corre, no de quien declara.
GATE = "MRS_PHASE5_GI_SOURCE_CONTROL"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
REVIEWED_BY_FACULTY = False

#: Las dos clases de procedencia, con los nombres que los arneses ya usaban: no se renombran al mudarse.
PUBLISHED = "PUBLISHED_EVIDENCE"
MODELLED = "MODELLING_DECISION"

#: Los cinco nombres, en el orden en que se declararon.
SUCCESSFUL = "SUCCESSFUL_HAEMOSTASIS"
PARTIAL = "PARTIAL_HAEMOSTASIS"
FAILED = "FAILED_HAEMOSTASIS"
REBLEEDING = "REBLEEDING_AFTER_HAEMOSTASIS"
REPEAT = "REBLEEDING_THEN_REPEAT_HAEMOSTASIS"

#: LOS CINCO DESENLACES. Cada fila lleva los cinco campos, y los dos últimos valen `None` en los que no los usan:
#: una fila con los mismos campos siempre es lo que permitió que los cinco salieran de **una** forma.
#:
#: PROCEDENCIA DE CADA NÚMERO, campo por campo, para que no haya que ir a buscarla:
#:   * `bleeding_after` 0,10 — la fracción residual que la familia ya declara; no se eligió aquí;
#:   * `bleeding_after` 0,40 y 1,00 — decisiones de modelado declaradas, separables en un encuentro de 2 a 4 horas;
#:   * `rebleeds_after_min` 45 y `repeat_after_rebleeding_min` 20 — decisiones de modelado declaradas: la literatura
#:     describe la conducta (que el resangrado ocurre, y que la repetición endoscópica es la respuesta), no el
#:     intervalo.
#: Ninguno está calibrado contra un dato clínico, y ninguno se cambió al mudarse.
OUTCOMES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    SUCCESSFUL: MappingProxyType({
        "bleeding_after": 0.10, "rebleeds_after_min": None,
        "repeat_after_rebleeding_min": None, "bleeding_after_repeat": None,
        "means": "el sangrado baja a la fracción residual que la familia ya declara"}),
    PARTIAL: MappingProxyType({
        "bleeding_after": 0.40, "rebleeds_after_min": None,
        "repeat_after_rebleeding_min": None, "bleeding_after_repeat": None,
        "means": "se consiguió menos: sigue sangrando a una fracción mayor"}),
    FAILED: MappingProxyType({
        "bleeding_after": 1.00, "rebleeds_after_min": None,
        "repeat_after_rebleeding_min": None, "bleeding_after_repeat": None,
        "means": "no se consiguió nada: la tasa no cambia"}),
    REBLEEDING: MappingProxyType({
        "bleeding_after": 0.10, "rebleeds_after_min": 45,
        "repeat_after_rebleeding_min": None, "bleeding_after_repeat": None,
        "means": "hemostasia conseguida y perdida: vuelve a la tasa completa a los 45 min"}),
    REPEAT: MappingProxyType({
        "bleeding_after": 0.10, "rebleeds_after_min": 45,
        "repeat_after_rebleeding_min": 20, "bleeding_after_repeat": 0.10,
        "means": "hemostasia conseguida, perdida y **recuperada**: la repetición endoscópica que la guía recomienda "
                 "ante un resangrado"}),
})
OUTCOME_NAMES = tuple(OUTCOMES)
#: Los cuatro campos que un arnés que sólo declaraba los cuatro primeros leía. Se nombran para que la vista
#: restringida no se escriba dos veces.
STAGE_FIELDS = ("bleeding_after", "rebleeds_after_min", "means")

#: QUÉ DISTINGUE A LOS CUATRO QUE EL MANDATO PIDE DIFERENCIAR, dicho con la forma del calendario y no con prosa.
#: `complete` es un calendario de un solo tramo con la fracción residual mínima; `partial`, uno de un solo tramo con
#: una fracción mayor; `failed`, uno de un solo tramo con la fracción intacta; `rebleeding`, dos tramos en los que el
#: segundo vuelve a 1,0. El quinto es el único de tres tramos.
OUTCOME_SHAPE: Mapping[str, str] = MappingProxyType({
    SUCCESSFUL: "un tramo, la fracción residual mínima: control completo",
    PARTIAL: "un tramo, una fracción intermedia: control parcial",
    FAILED: "un tramo, la fracción intacta: control fallido",
    REBLEEDING: "dos tramos, el segundo vuelve a la fracción intacta: resangrado",
    REPEAT: "tres tramos, el tercero vuelve a la fracción residual: resangrado y repetición",
})

#: La evidencia del quinto desenlace y del acoplamiento, con su clase. Las reglas de las seis etapas tienen la suya
#: en la vía de etapas y **no** se copian aquí: una declaración por cosa. Por la misma razón NO está aquí
#: `rebleeding_happens_after_successful_haemostasis` —que el resangrado tras una hemostasia endoscópica es un evento
#: reconocido—: esa fila la publicó la vía de etapas y allí se queda.
EVIDENCE: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "repeat_endoscopy_is_the_answer_to_rebleeding": MappingProxyType({
        "class": PUBLISHED,
        "says": "ante evidencia clínica de resangrado tras una hemostasia endoscópica inicial exitosa se recomienda "
                "repetir la endoscopia con hemostasia, antes que pasar a cirugía o a radiología intervencionista",
        "source": "ESGE 2021 (Gralnek et al.); el ensayo de repetición endoscópica frente a cirugía de Lau et al."}),
    "the_repeat_usually_works": MappingProxyType({
        "class": PUBLISHED,
        "says": "la repetición endoscópica consigue el control en la mayoría de los pacientes que resangran, de "
                "modo que un resangrado no es un desenlace terminal",
        "source": "la misma literatura de repetición endoscópica"}),
    "the_delay_to_the_repeat": MappingProxyType({
        "class": MODELLED,
        "says": "el tiempo entre el resangrado y la repetición es una decisión de modelado de este repositorio: la "
                "literatura describe la conducta, no un intervalo",
        "source": "decisión de modelado declarada, no un dato"}),
    "the_coupling_of_a_fraction_to_a_rate": MappingProxyType({
        "class": MODELLED,
        "says": "cómo una fracción residual se traduce a pérdida por minuto no está publicado: es el acoplamiento "
                "que el propio contribuidor del núcleo ya usa, aplicado por minuto",
        "source": "decisión de modelado declarada, no un dato"}),
    "no_universal_success_probability": MappingProxyType({
        "class": MODELLED,
        "says": "la proporción de pacientes en la que una hemostasia endoscópica consigue el control está "
                "publicada, pero esta capa NO la representa: un desenlace es del escenario, que lo nombra. "
                "Imponer aquí una probabilidad de éxito sería exactamente lo que el mandato prohíbe",
        "source": "decisión de diseño declarada; `no_probability_problems()` la comprueba sobre esta fuente"}),
})

#: LA FRONTERA, dentro del dato. El texto es el que la capa del laboratorio ya publica y dice lo mismo: el control de
#: la fuente **nunca** significa paciente curado, sangrado detenido, manejo completo ni alta segura.
WHAT_AN_OUTCOME_IS_NOT = (
    "un desenlace dice qué fracción de la pérdida rige en cada minuto, y nada más",
    "controlar la fuente no es reponer el volumen: el volumen es el que la reanimación deja",
    "controlar la fuente no es recuperar la perfusión: la presión, el relleno capilar y el lactato son lo que la "
    "fisiología haga después, y se leen por separado",
    "un control completo no es el paciente curado, el manejo completo ni un alta segura",
    "un procedimiento que nunca ocurrió no es un procedimiento que falló, aunque la sangre perdida coincida: la "
    "diferencia está en el registro, no en la cifra",
)

#: Por qué un desenlace de esta capa NO es el del paciente. Cada motivo basta solo, y hoy los cinco son verdaderos.
NO_FACULTY_REVIEW = "no_faculty_review_of_any_source_control_trajectory_exists"
NOT_READ_BY_ANY_ADAPTER = "no_registered_adapter_reads_these_outcomes"
BEHIND_A_GATE = "the_study_that_runs_them_is_gated_off_by_default"
NOT_IN_THE_CERTIFIED_MODULE = "the_certified_disease_module_carries_one_constant_fraction_per_case"
NO_RUNTIME_AUTHORITY = "common_core_runtime_authority_is_false"
AUTHORITY_BLOCKERS = (NO_FACULTY_REVIEW, NOT_READ_BY_ANY_ADAPTER, BEHIND_A_GATE, NOT_IN_THE_CERTIFIED_MODULE,
                      NO_RUNTIME_AUTHORITY)


class NotADeclaredOutcome(Exception):
    """Un desenlace que esta capa no declara. Falla cerrado; nunca inventa un calendario."""


def declaration(outcome_name: str) -> dict:
    """Los cinco campos de un desenlace. Falla cerrado ante un nombre que no está declarado."""
    if str(outcome_name) not in OUTCOMES:
        raise NotADeclaredOutcome(f"{outcome_name!r} is not one of the declared outcomes: {list(OUTCOMES)}")
    return dict(OUTCOMES[str(outcome_name)])


def stage_declaration(outcome_name: str) -> dict:
    """La vista restringida que la vía de etapas publicaba: sólo sus tres campos, para los cuatro primeros."""
    if str(outcome_name) == REPEAT:
        raise NotADeclaredOutcome(f"{REPEAT!r} is the fifth outcome and is not part of the four-outcome view")
    row = declaration(outcome_name)
    return {name: row[name] for name in STAGE_FIELDS}


def schedule_of(outcome_name: str) -> tuple:
    """El calendario: ``((minuto desde la hemostasia, fracción), ...)``, creciente y empezando en 0.

    Es la forma ÚNICA de la que salen los cinco. Antes de esta forma tres desenlaces eran instancias con una fracción
    constante y uno una subclase con una condición, y un quinto con dos cambios de fracción no cabía en ninguna.
    """
    row = declaration(outcome_name)
    out = [(0, float(row["bleeding_after"]))]
    if row["rebleeds_after_min"] is not None:
        out.append((int(row["rebleeds_after_min"]), 1.0))
        if row["repeat_after_rebleeding_min"] is not None:
            out.append((int(row["rebleeds_after_min"]) + int(row["repeat_after_rebleeding_min"]),
                        float(row["bleeding_after_repeat"])))
    return tuple(out)


def fraction_at(outcome_name: str, since_hemostasis_min: int) -> float:
    """La fracción que rige en un minuto contado desde la hemostasia. Antes de la hemostasia no rige ninguna."""
    if int(since_hemostasis_min) < 0:
        raise NotADeclaredOutcome("before the haemostasis there is no post-haemostasis fraction")
    ruling = None
    for at, fraction in schedule_of(outcome_name):
        if int(since_hemostasis_min) >= at:
            ruling = fraction
    return float(ruling)


def segments(outcome_name: str) -> int:
    """Cuántos tramos tiene el calendario. Es lo que distingue los cuatro que el mandato pide diferenciar."""
    return len(schedule_of(outcome_name))


def authority_problems() -> list:
    """Por qué un desenlace de esta capa **no** es el del paciente. **Hoy nunca es vacía.**

    Declarados aquí y medidos fuera, igual que en `laboratory_site`: este paquete no importa nada del repositorio,
    de modo que no puede leer por sí mismo la bandera de autoridad ni el censo de adaptadores. Quien los mide es
    `test_gi_source_control_outcomes.py`, que lee la bandera real y recorre el árbol.
    """
    return [
        f"{NO_FACULTY_REVIEW}: ninguna persona docente ha revisado ninguna trayectoria de control de la fuente",
        f"{NOT_READ_BY_ANY_ADAPTER}: ningún adaptador registrado lee estos desenlaces",
        f"{BEHIND_A_GATE}: el estudio que los corre vive detrás de `{GATE}`, apagada por omisión",
        f"{NOT_IN_THE_CERTIFIED_MODULE}: el módulo de enfermedad del núcleo certificado lleva UNA fracción residual "
        "constante por caso, así que cuatro de los cinco sólo existen en una capa de desarrollo",
        f"{NO_RUNTIME_AUTHORITY}: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
    ]


def no_probability_problems(path: Any = None) -> list:
    """Toda aparición de azar o de una tasa de éxito en ESTA fuente. Vacía = ninguna. Comprobado por AST.

    La prohibición del mandato —«sin imponer una probabilidad universal de éxito»— se cumple por **ausencia**, y una
    ausencia hay que medirla: basta con que alguien importe `random` o declare una tasa para que deje de ser cierta.
    """
    import ast
    import pathlib
    forbidden_modules = {"random", "secrets", "numpy", "statistics"}
    forbidden_names = {"random", "choice", "choices", "sample", "uniform", "gauss", "randint", "shuffle", "seed",
                       "probability", "success_rate", "p_success", "rate_of_success"}
    source = pathlib.Path(path or __file__).resolve().read_text(encoding="utf-8")
    #: Las palabras de la propia lista de arriba aparecen en esta fuente porque son LA LISTA. Lo que se mide son los
    #: nombres que el código **usa**, no las cadenas que los nombran, así que las constantes de texto no se miran y
    #: los nombres de estas dos variables se excluyen: un detector que se caza a sí mismo no mide la fuente.
    own = {"forbidden_modules", "forbidden_names", "source", "found", "node", "alias", "path"}
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [{"que": "IMPORTA_UN_MODULO_DE_AZAR", "nombre": alias.name}
                      for alias in node.names if alias.name.split(".")[0] in forbidden_modules]
        elif isinstance(node, ast.ImportFrom) and str(node.module or "").split(".")[0] in forbidden_modules:
            found.append({"que": "IMPORTA_UN_MODULO_DE_AZAR", "nombre": node.module})
        elif isinstance(node, ast.Name) and node.id in forbidden_names and node.id not in own:
            found.append({"que": "NOMBRA_UNA_TASA_O_UN_SORTEO", "nombre": node.id})
        elif isinstance(node, ast.Attribute) and node.attr in forbidden_names:
            found.append({"que": "NOMBRA_UNA_TASA_O_UN_SORTEO", "nombre": node.attr})
    return found


def what_this_layer_does_not_do() -> tuple:
    return ("no corre fisiología y no construye ningún contribuidor: sólo dice qué fracción rige en cada minuto",
            "no impone ninguna probabilidad de éxito: un desenlace es del escenario, que lo nombra",
            "no concede autoridad: `authority_problems()` nunca está vacía",
            "no cambia lo que ve el residente: ninguna pantalla la importa",
            "no elige ni calibra ninguna magnitud: los números vienen declarados de los arneses que los publicaron",
            "no evalúa la compuerta: la nombra, para que quien corra la lea de un solo sitio",
            "no importa nada del repositorio: sólo `typing` y `types` (y `ast` dentro de su propia comprobación)")
