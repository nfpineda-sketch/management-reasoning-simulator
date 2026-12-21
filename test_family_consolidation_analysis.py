"""Consolidación de las familias migradas al núcleo común: qué comparten DE VERDAD, medido (FD-MANDATE-02).

QUÉ ES Y QUÉ NO ES. Esto no es fisiología nueva, no es un segundo simulador y no elige ninguna magnitud clínica.
Es una capa de la Fase 3, **fuera de** ``clinical_core/``, que **sólo lee**: abre cada familia por el mismo
adaptador certificado que usa la sombra (``runtime_shadow_families.ADAPTERS``), la corre por la primitiva única
del núcleo (``clinical_core.integration.run``) y **mide** tres cosas que hasta ahora sólo estaban declaradas
familia por familia:

1. **La superficie de escritura** de cada familia: qué coordenada común toca cada escritor suyo, leída de la
   procedencia del propio núcleo (``MinuteRecord``), nunca de un docstring.
2. **La actividad** de cada mecanismo común en cada familia: qué canal, qué coordenada auxiliar y qué lectura
   derivada se mueven, y **contra su control negativo** —la misma llegada y el mismo perfil **sin** los escritores
   de la familia—, de modo que lo que trae la llegada no se le atribuye al mecanismo.
3. **El punto de perfil** con el que corre cada familia, campo por campo, para separar un mecanismo
   *estructuralmente compartido* de uno *compartido y con el mismo número*.

POR QUÉ IMPORTA LA TERCERA. Las seis familias corren el MISMO código común, así que «comparten el mecanismo» es
cierto por construcción y no dice nada. Lo que decide si una consolidación existe es si el mecanismo compartido
está **encendido** y **con el mismo valor** en cada familia. Medido: de los 76 campos del perfil común, 44 son
idénticos en las seis, 16 están en ``None`` en las seis —fisiología común que **ninguna familia lee**— y 16 se
parten. Las particiones están en ``PROFILE_SPLITS`` y ninguna de ellas es un juicio: son el resultado de leer
los seis perfiles.

LAS TRES CLASES, COMO EN LA ETAPA 3B. ``development_trajectory`` las fijó para una familia; aquí se usan igual y
sin redefinirlas: ``COMMON_MECHANISM`` (la fisiología compartida), ``DISEASE_MECHANISM`` (lo que aporta el módulo
de enfermedad) y ``CASE_PROPERTY`` (lo que trae este paciente). El control negativo es justamente lo que separa la
tercera de las otras dos.

LO QUE ESTE MÓDULO NO HACE. No escribe nada, no persiste nada, no llama a ninguna IA, no toca el lector, no toca
``clinical_core/``, no amplía ninguna autoridad (``COMMON_CORE_RUNTIME_AUTHORITY`` sigue en ``False``), ninguna
pantalla lo importa y no elige ni calibra ningún parámetro. Donde la consolidación exige decidir una magnitud o un
significado clínico, este módulo **nombra la decisión** en ``OPEN_DECISIONS`` y no la toma.

POR QUÉ SE LLAMA ASÍ. Este módulo alcanza ``clinical_core`` y ``runtime_shadow_families``, y el invariante de
aislamiento de la Fase 3 (``test_shadow_core_isolation``) sólo exime de eso a los módulos de la **capa de sombra
declarada** (``runtime_shadow.LAYER_SOURCES``) y al código de prueba. No pertenece a esa capa —nada registrado lo
lee, y añadirlo a ``LAYER_SOURCES`` cambiaría la capa que cubre el digesto de los artefactos—, así que es lo que de
verdad es: un **arnés de medición al lado de las pruebas**, con el nombre que ya llevan los demás arneses de este
tipo (``test_tone_pathway_analysis.py``). El invariante es correcto y cazó la violación cuando el módulo se llamaba
``family_consolidation.py``. No define ninguna función ``test_*``: pytest no recoge nada de aquí.

CADA CIFRA DE ``MEASURED`` SE RECALCULA EN ``test_family_consolidation.py``: el registro no puede quedar viejo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, fields
from typing import Mapping

import runtime_shadow_families as rsf

MODULE_VERSION = "P3-FAM-1"

#: Las clases de mecanismo de la etapa 3B, reutilizadas sin redefinirlas.
COMMON_MECHANISM = "COMMON_MECHANISM"
DISEASE_MECHANISM = "DISEASE_MECHANISM"
CASE_PROPERTY = "CASE_PROPERTY"

#: Los doce canales escalares del núcleo, por su nombre en ``CoreState``. R (ritmo) es una máquina de estados y se
#: mide aparte.
CHANNELS = ("V", "T", "P", "L", "G", "W", "D", "N", "hb", "glucose", "k")
#: Las coordenadas de la memoria común (``AuxiliaryState``). Cada una es un mecanismo común con su propio escritor.
AUXILIARY = ("lactate_excess_mmol_l", "sympathetic_drive", "oxygen_demand", "collapse_burden",
             "metabolic_acid_burden", "mechanics_efficiency", "respiratory_distress", "central_availability",
             "systemic_stress", "vasodilatory_burden", "systemic_encephalopathy_burden", "vasoconstrictor_support")
#: Las vías por las que un escritor de familia alcanza una coordenada común que NO es un canal.
NON_CHANNEL_ROUTES = ("blood", "mechanics", "distress", "availability", "systemic_stress", "vasodilation",
                      "vasoconstriction", "demand", "transitions", "settings")
#: El horizonte de la medición. Es el de las baterías de aceptación de la sombra y no se elige por su resultado.
HORIZON_MIN = 60


# -- 1 · El punto de perfil de cada familia -------------------------------------------------------------------

def profiles() -> dict:
    """El perfil común comprometido de cada familia, por su propio adaptador certificado.

    ``runtime_shadow_families.COMMITTED`` y no la cadena ``"committed"``: un nombre de punto que la capa no
    conoce NO falla, se lee como la esquina superior de la región (``UNKNOWN_POINT_READS_AS_UPPER_CORNER``).
    """
    return {family: adapter.profile(rsf.COMMITTED) for family, adapter in sorted(rsf.ADAPTERS.items())}


SHARED_IDENTICAL = "SHARED_IDENTICAL"
SHARED_UNSET = "SHARED_UNSET_IN_EVERY_FAMILY"
SPLIT = "SPLIT_ACROSS_FAMILIES"


def profile_matrix() -> dict:
    """Campo por campo del perfil común: su valor en cada familia y cómo queda clasificado.

    Tres clases y ninguna es un juicio clínico:

    * ``SHARED_IDENTICAL`` -- el mismo valor en las seis: el mecanismo está compartido Y calibrado igual;
    * ``SHARED_UNSET_IN_EVERY_FAMILY`` -- ``None`` en las seis: el mecanismo existe en el núcleo y **ninguna
      familia certificada lo lee**;
    * ``SPLIT_ACROSS_FAMILIES`` -- las familias no corren el mismo valor, así que «comparten el mecanismo» es
      cierto sólo estructuralmente. ``set_in`` dice en cuáles está activo (ni ``None`` ni ``False``).
    """
    per_family = profiles()
    families = tuple(sorted(per_family))
    rows = {}
    for field in fields(next(iter(per_family.values()))):
        values = {family: getattr(per_family[family], field.name) for family in families}
        distinct = {repr(value) for value in values.values()}
        if len(distinct) == 1:
            kind = SHARED_UNSET if values[families[0]] is None else SHARED_IDENTICAL
        else:
            kind = SPLIT
        row = {"classification": kind, "values": values}
        if kind is SPLIT or kind == SPLIT:
            row["set_in"] = tuple(family for family in families
                                  if values[family] is not None and values[family] is not False)
        rows[field.name] = row
    return rows


def profile_splits() -> dict:
    """Las particiones del perfil: para cada conjunto de familias donde un campo está activo, qué campos son.

    Es la lectura que contesta «qué mecanismos comparten de verdad»: un campo activo en las seis y con el mismo
    valor está consolidado; uno activo en un subconjunto es, por medición, propio de ese subconjunto.
    """
    groups: dict[tuple, list] = {}
    for name, row in profile_matrix().items():
        if row["classification"] != SPLIT:
            continue
        groups.setdefault(row["set_in"], []).append(name)
    return {key: tuple(sorted(value)) for key, value in sorted(groups.items(), key=lambda item: -len(item[1]))}


# -- 2 · La superficie de escritura, leída de la procedencia del núcleo ----------------------------------------

@dataclass(frozen=True)
class CaseRun:
    """Una corrida de desarrollo de un caso certificado, y su control negativo, por el adaptador de su familia."""

    family: str
    case_id: str
    minutes: int
    #: coordenada -> {fuente: total escrito}, de la propia procedencia por minuto del núcleo.
    direct: Mapping[str, Mapping[str, float]]
    #: ruta no-canal -> las fuentes que la usaron.
    routes: Mapping[str, tuple]
    #: canal / auxiliar / lectura -> (llegada, final) donde el valor cambió CON los escritores de la familia.
    moved: Mapping[str, tuple]
    #: lo mismo SIN los escritores de la familia: lo que trae la llegada, nunca el mecanismo de la familia.
    moved_without_writers: Mapping[str, tuple]

    @property
    def family_attributable(self) -> tuple:
        """Las coordenadas que se mueven y que el control negativo NO mueve, o mueve a otro sitio."""
        return tuple(sorted(name for name, pair in self.moved.items()
                            if self.moved_without_writers.get(name) != pair))


def _snapshot(state, derived) -> dict:
    values = {name: getattr(state, name) for name in CHANNELS}
    values.update({f"aux.{name}": getattr(state.aux, name) for name in AUXILIARY})
    values.update({f"read.{name}": value for name, value in derived.to_dict().items() if name != "minute"})
    return values


def _moved(first: Mapping, last: Mapping) -> dict:
    return {name: (first[name], last[name]) for name in first if first[name] != last[name]}


def run_case(family: str, case_id: str, minutes: int = HORIZON_MIN) -> CaseRun | None:
    """Correr un caso certificado por su adaptador, y su control negativo, y medir las dos cosas.

    El control negativo es LA MISMA llegada y EL MISMO perfil sin los escritores de la familia. No es otro
    paciente ni otra configuración: es la resta que separa ``CASE_PROPERTY`` de ``DISEASE_MECHANISM``.
    """
    from clinical_core import integration, provenance
    from clinical_core.state import SCALAR_CHANNELS

    runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
    if runner is None or runner.anchors is None:
        return None
    writers = runner.contributors()
    with_writers = integration.run(runner.anchors, writers, minutes, runner.profile)
    without = integration.run(runner.anchors, (), minutes, runner.profile)

    direct = {}
    for channel in SCALAR_CHANNELS:
        totals = {key: value for key, value in provenance.attribution(with_writers.records, channel).items()
                  if value != 0.0}
        if totals:
            direct[channel.value] = totals
    routes = {}
    for route in NON_CHANNEL_ROUTES:
        sources = sorted({item.source.key for record in with_writers.records for item in getattr(record, route, ())})
        if sources:
            routes[route] = tuple(sources)

    derived_with, derived_without = with_writers.derived(), without.derived()
    moved = _moved(_snapshot(with_writers.states[0], derived_with[0]),
                   _snapshot(with_writers.states[-1], derived_with[-1]))
    moved_without = _moved(_snapshot(without.states[0], derived_without[0]),
                           _snapshot(without.states[-1], derived_without[-1]))
    return CaseRun(family, case_id, minutes, direct, routes, moved, moved_without)


def runs(minutes: int = HORIZON_MIN) -> dict:
    """Una corrida por cada caso que cada adaptador certifica. Diez casos, seis familias."""
    out = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            run = run_case(family, case_id, minutes)
            if run is not None:
                out[f"{family}/{case_id}"] = run
    return out


def lung_water_owners() -> dict:
    """Por familia: qué escritor suyo DECLARA la autoridad del agua pulmonar (``Contributor.lung_water_authority``).

    Declararla no es generarla. P2O-3 permite que una familia se adueñe de L **con generación cero** para
    apagar el acoplamiento común de sobrecarga sin añadir agua: es exactamente lo que hace la embolia pulmonar.
    Por eso «no hay escritor de L» y «hay un dueño de L que escribe 0» son dos cosas distintas y se miden aparte.
    """
    out = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        owners = set()
        for case_id in adapter.cases:
            for writer in adapter.writers(case_id, rsf.COMMITTED):
                if getattr(writer, "lung_water_authority", False):
                    owners.add(writer.source.key)
        out[family] = tuple(sorted(owners))
    return out


def write_surface(minutes: int = HORIZON_MIN) -> dict:
    """Por familia: qué coordenada común escribe un escritor SUYO y cuál escribe el propio núcleo.

    La distinción es la que importa para la consolidación: una coordenada que sólo escribe el núcleo es un
    acoplamiento común que la familia hereda; una que escribe el módulo de enfermedad es su aporte.

    ``routes`` nombra la vía no-canal por la que el módulo actuó. Importa porque una atribución sobre un canal no
    siempre es una escritura directa: la hemorragia digestiva aparece en V porque el integrador atribuye a su
    módulo el delta que produce su ``BloodFlow``, y escribir V o la hemoglobina directamente está prohibido
    (``integration._check_owned``). ``lung_water_generated`` separa un dueño de L que genera agua de uno que
    declara la autoridad y escribe 0.
    """
    owners = lung_water_owners()
    surface = {}
    for key, run in runs(minutes).items():
        family = run.family
        entry = surface.setdefault(family, {"disease_writes": set(), "core_writes": set(), "routes": set(),
                                            "cases": [], "lung_water_generated": 0.0})
        entry["cases"].append(run.case_id)
        for channel, totals in run.direct.items():
            for source, amount in totals.items():
                target = "core_writes" if source.startswith("core_coupling:") else "disease_writes"
                entry[target].add(channel)
                if channel == "L" and target == "disease_writes":
                    entry["lung_water_generated"] = math.fsum([entry["lung_water_generated"], amount])
        for route, sources in run.routes.items():
            if any(not source.startswith("core_coupling:") for source in sources):
                entry["routes"].add(route)
    return {family: {"cases": tuple(entry["cases"]),
                     "disease_writes": tuple(sorted(entry["disease_writes"])),
                     "core_writes": tuple(sorted(entry["core_writes"])),
                     "routes": tuple(sorted(entry["routes"])),
                     "lung_water_owner": owners.get(family, ()),
                     "lung_water_generated": entry["lung_water_generated"]}
            for family, entry in sorted(surface.items())}


# -- 2b · Qué vía común EJERCE cada familia, con la resta del control negativo ---------------------------------

#: Una vía común se ejerce por la familia, se mueve sólo por la llegada del caso, o no se toca.
CAUSAL = "EXERCISED_BY_THE_FAMILY"
ARRIVAL = "MOVES_FROM_THE_ARRIVAL_ALONE"
UNTOUCHED = "NOT_TOUCHED"


def _couplings_fired(anchors, contributors, profile, minutes: int) -> set:
    """Las vías del PROPIO núcleo que escribieron algo distinto de cero en una corrida.

    Sólo fuentes ``core_coupling``: un acoplamiento común es del núcleo, no del módulo de enfermedad. Un delta de
    cero y un cambio auxiliar que no cambia nada no cuentan como disparo.
    """
    from clinical_core import integration
    trajectory = integration.run(anchors, contributors, minutes, profile)
    fired = set()
    for record in trajectory.records:
        for delta in record.deltas:
            if delta.amount != 0.0 and delta.source.kind.value == "core_coupling":
                fired.add(f"{delta.channel.value} <- {delta.source.id}")
        for change in record.auxiliary:
            if change.before != change.after:
                fired.add(f"aux.{change.quantity} <- {change.source.id}")
    return fired


def coupling_matrix(minutes: int = HORIZON_MIN) -> dict:
    """Vía común -> familia -> si la EJERCE la familia, si se mueve sola desde la llegada, o si no se toca.

    Es la lectura que contesta de verdad «¿comparten los mecanismos comunes?». Que las seis corran el mismo
    código es cierto por construcción y no demuestra nada; lo que se mide aquí es cuáles de las vías comunes
    **disparan**, y de ésas cuáles disparan **por el mecanismo de la familia** y no porque la llegada del caso
    traiga una deuda, un exceso de lactato o una carga ácida que luego decae.
    """
    with_writers, without_writers = {}, {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        fired, baseline = set(), set()
        for case_id in adapter.cases:
            runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
            if runner is None or runner.anchors is None:
                continue
            fired |= _couplings_fired(runner.anchors, runner.contributors(), runner.profile, minutes)
            baseline |= _couplings_fired(runner.anchors, (), runner.profile, minutes)
        with_writers[family], without_writers[family] = fired, baseline
    names = sorted(set().union(*with_writers.values(), *without_writers.values()))
    matrix = {}
    for name in names:
        row = {}
        for family in with_writers:
            if name in with_writers[family] and name not in without_writers[family]:
                row[family] = CAUSAL
            elif name in without_writers[family]:
                row[family] = ARRIVAL
            else:
                row[family] = UNTOUCHED
        matrix[name] = {"per_family": row,
                        "exercised_by": tuple(sorted(f for f, v in row.items() if v == CAUSAL)),
                        "arrival_only_in": tuple(sorted(f for f, v in row.items() if v == ARRIVAL))}
    return matrix


SHARED_PATHWAY_CEILING = "NO_COMMON_PATHWAY_IS_EXERCISED_BY_MORE_THAN_TWO_FAMILIES"


def per_family_pathways(minutes: int = HORIZON_MIN) -> dict:
    """La vista inversa de ``coupling_matrix``: por familia, qué vía común comparte y cuál ejerce ella sola.

    Contesta directamente la pregunta del encargo —qué mecanismos comparten de verdad y cuáles siguen siendo
    propios de una—. «Propia» aquí es una medición, no un diseño: la vía es común y está en el núcleo; lo que es
    de una sola familia es que alguien la ejerza.
    """
    matrix = coupling_matrix(minutes)
    out = {}
    for family in sorted(rsf.ADAPTERS):
        exercised = [name for name, row in matrix.items() if family in row["exercised_by"]]
        out[family] = {
            "shared": tuple(sorted(name for name in exercised if len(matrix[name]["exercised_by"]) > 1)),
            "alone": tuple(sorted(name for name in exercised if len(matrix[name]["exercised_by"]) == 1)),
            "arrival_only": tuple(sorted(name for name, row in matrix.items()
                                         if family in row["arrival_only_in"])),
        }
    return out


# -- 2c · La capa de intervención: qué orden mapea cada familia y qué escritor común no mapea ninguna ----------

MAPPED = "MAPPED"
DECLARED_GAP = "DECLARED_GAP"
NOT_NAMED = "NOT_NAMED_BY_THIS_FAMILY"

#: Los contribuidores de intervención que el núcleo común ya tiene, con el módulo donde viven. Un escritor común
#: existente que ningún adaptador construye es fisiología de tratamiento compartida sin entrada: se nombra.
COMMON_INTERVENTION_WRITERS = {
    "Crystalloid": "clinical_core.interventions.fluids",
    "PackedRedCells": "clinical_core.interventions.fluids",
    "ProtonPumpInhibitor": "clinical_core.interventions.modifiers",
    "Oxygen": "clinical_core.interventions.oxygen",
    "EndoscopicHemostasis": "clinical_core.logistics",
    "Norepinephrine": "clinical_core.vascular_support",
}


def intervention_matrix() -> dict:
    """Tipo de orden -> familia -> mapeada, hueco declarado, o no nombrada por esa familia.

    Se lee de los propios adaptadores (``maps`` y ``gaps_declared``), que es lo que la sombra ejerce, y no de la
    documentación de cada migración.
    """
    families = tuple(sorted(rsf.ADAPTERS))
    maps = {family: frozenset(rsf.ADAPTERS[family].maps) for family in families}
    gaps = {family: frozenset(rsf.ADAPTERS[family].gaps_declared) for family in families}
    kinds = sorted(set().union(*maps.values(), *gaps.values()))
    matrix = {}
    for kind in kinds:
        row = {family: (MAPPED if kind in maps[family]
                        else DECLARED_GAP if kind in gaps[family] else NOT_NAMED) for family in families}
        matrix[kind] = {
            "per_family": row,
            "mapped_in": tuple(sorted(f for f, v in row.items() if v == MAPPED)),
            "gap_in": tuple(sorted(f for f, v in row.items() if v == DECLARED_GAP)),
            "reasons": {f: rsf.ADAPTERS[f].gaps_declared[kind] for f, v in row.items() if v == DECLARED_GAP},
        }
    return matrix


def unmapped_common_writers() -> dict:
    """Escritores de intervención que el núcleo común tiene y que ningún adaptador registrado construye.

    Se comprueba sobre el código del módulo de adaptadores, que es el único sitio donde un adaptador puede
    construir uno: el contrato de ``RuntimeFamilyAdapter.interventions`` prohíbe inventar un contribuidor en otro
    sitio. Un escritor que sólo nombra la capa de desarrollo (la norepinefrina, por la autoridad viva) cuenta
    como no mapeado por ninguna familia, porque eso es exactamente lo que es.
    """
    import inspect
    source = inspect.getsource(rsf)
    return {name: where for name, where in sorted(COMMON_INTERVENTION_WRITERS.items()) if name not in source}


INTERVENTION_MAPPED_IN_ONE_AND_A_GAP_IN_OTHERS = "COMMON_INTERVENTION_MAPPED_IN_ONE_FAMILY_AND_A_GAP_IN_OTHERS"
COMMON_WRITERS_NO_FAMILY_MAPS = "COMMON_INTERVENTION_WRITERS_NO_FAMILY_ADAPTER_BUILDS"


# -- 3 · Las incoherencias entre familias, cada una calculada --------------------------------------------------

#: Un hallazgo: qué se midió, en qué familias, y qué decisión abre. Ninguno elige una magnitud clínica.
@dataclass(frozen=True)
class Finding:
    code: str
    families: tuple
    what: str
    measured: Mapping
    decision: str | None = None


L_WRITTEN_WITHOUT_READER = "LUNG_WATER_WRITTEN_WITHOUT_A_READER"
L_READER_WITHOUT_WRITER = "LUNG_WATER_READER_WITHOUT_A_WRITER"
COMMON_POINT_NOT_CARRIED_BY_ITS_OWN_FAMILY = "COMMON_REFERENCE_POINT_NOT_CARRIED_BY_THE_FAMILY_IT_CAME_FROM"
ACID_BASE_ABSENT_IN_ONE_FAMILY = "COMMON_ACID_BASE_PHYSIOLOGY_ABSENT_IN_ONE_FAMILY"
BAROREFLEX_ABSENT_IN_THE_BLEEDING_FAMILY = "BAROREFLEX_ABSENT_IN_THE_ONLY_HYPOVOLAEMIC_FAMILY"
W_HAS_NO_WRITER = "VENTILATION_CHANNEL_W_HAS_NO_WRITER_IN_ANY_FAMILY"
OXYGENATION_NOT_REACHED_BY_VENTILATION = "OXYGENATION_IS_NEVER_REACHED_THROUGH_VENTILATION"
UNKNOWN_POINT_READS_AS_UPPER = "UNKNOWN_POINT_READS_AS_UPPER_CORNER"
COMMON_FIELDS_NO_FAMILY_READS = "COMMON_PROFILE_FIELDS_NO_CERTIFIED_FAMILY_READS"

#: El campo de perfil que declara el acoplamiento agua pulmonar -> intercambio gaseoso.
L_TO_G = "lung_water_to_gas_exchange_gain"
#: Los tres campos de la fisiología ácido-base común.
ACID_BASE_FIELDS = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")
#: Los dos campos del barorreflejo común.
BAROREFLEX_FIELDS = ("baroreflex_to_sympathetic_gain", "baroreflex_map_set_mmhg")


def _generates_lung_water(surface: Mapping, family: str) -> bool:
    """Genera agua pulmonar de verdad: su módulo escribe L y el total escrito no es 0."""
    entry = surface.get(family, {})
    return "L" in entry.get("disease_writes", ()) and entry.get("lung_water_generated", 0.0) != 0.0


def findings(minutes: int = HORIZON_MIN) -> tuple:
    """Las incoherencias entre familias, calculadas sobre la medición, no declaradas.

    Cada una va con el conjunto de familias que la exhibe y con las cifras exactas que la fijan. Ninguna
    propone una magnitud: donde haría falta una, va la decisión docente en ``decision``.
    """
    matrix = profile_matrix()
    surface = write_surface(minutes)
    per_case = runs(minutes)
    out = []

    # (0) el hallazgo central: el techo de familias que EJERCEN una misma vía común.
    couplings = coupling_matrix(minutes)
    ceiling = max((len(row["exercised_by"]) for row in couplings.values()), default=0)
    out.append(Finding(
        SHARED_PATHWAY_CEILING, tuple(sorted(rsf.ADAPTERS)),
        "las seis familias corren el MISMO código común, así que «comparten los mecanismos» es cierto por "
        f"construcción. Medido con la resta del control negativo, ninguna de las {len(couplings)} vías comunes "
        f"que llegan a disparar la ejercen más de {ceiling} de las seis familias, y la vía ácido-base, que dispara "
        "en cuatro, no la ejerce causalmente ninguna: en las cuatro se mueve sólo porque la llegada del caso trae "
        "una carga que decae. La cinética del lactato dispara en las seis y la ejerce una",
        {"pathways": len(couplings), "ceiling": ceiling,
         "exercised_by_count": {name: len(row["exercised_by"]) for name, row in couplings.items()},
         "arrival_only": {name: row["arrival_only_in"] for name, row in couplings.items()
                          if row["arrival_only_in"]}},
        "No abre una decisión por sí misma: es la medida de cuánto le falta a la consolidación. Lo que la "
        "aumentaría son exactamente las cuatro decisiones de ``OPEN_DECISIONS``."))

    # (0b) la capa de intervención: la misma orden mapeada en una familia y hueco en otra.
    interventions = intervention_matrix()
    both = {kind: row for kind, row in interventions.items() if row["mapped_in"] and row["gap_in"]}
    if both:
        from clinical_core import legacy_adapter
        out.append(Finding(
            INTERVENTION_MAPPED_IN_ONE_AND_A_GAP_IN_OTHERS,
            tuple(sorted({family for row in both.values() for family in row["mapped_in"] + row["gap_in"]})),
            "la misma clase de orden está MAPEADA en una familia y declarada como hueco en otras, y el escritor "
            "que la ejecuta es común y agnóstico de familia. Lo que falta no es fisiología: es el mapeo de "
            "entrega del adaptador. La compuerta está medida y es explícita: "
            f"``legacy_adapter.SUPPORTED_FAMILIES`` vale {sorted(legacy_adapter.SUPPORTED_FAMILIES)}",
            {kind: {"mapped_in": row["mapped_in"], "gap_in": row["gap_in"], "reasons": row["reasons"]}
             for kind, row in both.items()},
            "No es una decisión clínica: certificar el mapeo de fluidos de otra familia es trabajo de ingeniería "
            "sobre una fisiología común que ya existe. Sí es una decisión de ALCANCE, porque amplía lo que la "
            "sombra de esas familias ejerce."))
    orphans = unmapped_common_writers()
    if orphans:
        out.append(Finding(
            COMMON_WRITERS_NO_FAMILY_MAPS, tuple(sorted(rsf.ADAPTERS)),
            "escritores de intervención que el núcleo común ya tiene y que ningún adaptador de familia construye: "
            "fisiología de tratamiento compartida, certificada, y sin entrada desde ninguna familia. La "
            "norepinefrina está entre ellos y no es un olvido: la ejerce la autoridad viva de desarrollo de GI "
            "por su propio camino, no el mapeo de un adaptador",
            {"writers": orphans,
             "only_order_mapped_in_every_family": tuple(kind for kind, row in interventions.items()
                                                        if len(row["mapped_in"]) == len(rsf.ADAPTERS))},
            None))

    # (1) y (2): el canal L tiene generadores en un conjunto de familias y lector en OTRO.
    writers_of_l = tuple(family for family in surface if _generates_lung_water(surface, family))
    readers_of_l = matrix[L_TO_G]["set_in"]
    write_no_read = tuple(sorted(set(writers_of_l) - set(readers_of_l)))
    read_no_write = tuple(sorted(set(readers_of_l) - set(writers_of_l)))
    if write_no_read:
        detail = {}
        for key, run in per_case.items():
            if run.family in write_no_read:
                detail[key] = {"L_end": run.moved.get("L", (0.0, 0.0))[1], "G_moved": "G" in run.moved,
                               "spo2_moved": "read.spo2" in run.moved}
        out.append(Finding(
            L_WRITTEN_WITHOUT_READER, write_no_read,
            "el módulo de enfermedad escribe agua pulmonar en el canal común L y el perfil de esa familia no "
            "declara el acoplamiento L -> G, así que esa agua pulmonar no alcanza el intercambio gaseoso, la "
            "SpO2 ni nada aguas abajo: es una escritura que no se lee",
            detail,
            "Decisión docente: o la congestión de esa familia transmite al intercambio gaseoso como en edema y "
            "embolia (y entonces hay que nombrar la ganancia, que es una magnitud clínica), o L en esa familia "
            "es declaradamente una observación y no una vía (lo que ya dice su capa de observación), y entonces "
            "dos familias dan dos significados distintos al MISMO canal común."))
    if read_no_write:
        detail = {}
        for key, run in per_case.items():
            if run.family not in read_no_write:
                continue
            detail[key] = {
                "L_moved": "L" in run.moved,
                "lung_water_owner": surface[run.family]["lung_water_owner"],
                "lung_water_generated": surface[run.family]["lung_water_generated"],
                "spo2_moved": "read.spo2" in run.moved,
            }
        out.append(Finding(
            L_READER_WITHOUT_WRITER, read_no_write,
            "el perfil declara el acoplamiento L -> G y la familia no genera agua pulmonar, así que el lector "
            "está declarado y nunca se ejerce. Las dos razones no son la misma: el asma NO tiene escritor de L "
            "(el campo viaja en su perfil por uniformidad con las migraciones de edema y embolia, "
            "``asthma_migration.profile``), y la embolia pulmonar SÍ tiene un dueño de L que escribe "
            "deliberadamente 0, que es la autoridad de P2O-3 usada para apagar el acoplamiento común de "
            "sobrecarga sin añadir agua. La primera es un campo sin uso; la segunda es un mecanismo usado al "
            "revés, y está declarada en su propia migración",
            detail,
            None))

    # (3), (4) y (5): el punto común de referencia y los mecanismos que una sola familia no corre.
    gi_alone = tuple(name for name, row in matrix.items()
                     if row["classification"] == SPLIT and "gi_bleed" not in row["set_in"]
                     and len(row["set_in"]) == 5)
    split_by_value = tuple(name for name, row in matrix.items()
                          if row["classification"] == SPLIT and len(row["set_in"]) == 6)
    if gi_alone or split_by_value:
        out.append(Finding(
            COMMON_POINT_NOT_CARRIED_BY_ITS_OWN_FAMILY, ("gi_bleed",),
            "las cinco familias no hemorrágicas corren EL MISMO punto común de referencia "
            "(``acs_reference.common_profile``, declarado como «un punto de la incertidumbre común que cargan los "
            "paquetes de GI») y la hemorragia digestiva corre el perfil del cierre (``derived.DEFAULT_PROFILE``). "
            "El punto se derivó de los paquetes de GI y GI es la única familia que no lo lleva",
            {"absent_in_gi": gi_alone, "different_value_in_gi": split_by_value,
             "values": {name: matrix[name]["values"] for name in sorted(gi_alone + split_by_value)}},
            "Decisión docente: o se mueve GI al punto común —lo que cambia la presión, la FC, el lactato y la "
            "consciencia de la familia que HOY tiene autoridad viva de desarrollo y de la que cuelgan la "
            "instantánea ratificada y las concesiones publicadas—, o se declara que GI corre el perfil del cierre "
            "a propósito y entonces «mecanismo común» no implica «mismo número»."))
    missing_acid = tuple(family for field in ACID_BASE_FIELDS
                         for family in sorted(matrix[field]["values"])
                         if matrix[field]["values"][family] is None)
    if missing_acid:
        affected = tuple(sorted(set(missing_acid)))
        out.append(Finding(
            ACID_BASE_ABSENT_IN_ONE_FAMILY, affected,
            "los tres campos de la fisiología ácido-base común están en None en estas familias y con el mismo "
            "valor en las demás, así que la carga ácida metabólica es idénticamente 0 ahí: el impulso "
            "respiratorio por acidosis, que es un mecanismo COMÚN, no existe en esas familias",
            {"fields": ACID_BASE_FIELDS,
             "acid_burden_moved": {key: "aux.metabolic_acid_burden" in run.moved
                                   for key, run in per_case.items()},
             "values": {field: matrix[field]["values"] for field in ACID_BASE_FIELDS}},
            "Decisión docente: encenderla exige nombrar la ganancia, la constante de aclaramiento y la del "
            "impulso para esa familia; son tres magnitudes clínicas y este módulo no elige ninguna."))
    baro_off = tuple(sorted({family for field in BAROREFLEX_FIELDS
                             for family, value in matrix[field]["values"].items()
                             if value in (None, 0.0)}))
    if baro_off:
        out.append(Finding(
            BAROREFLEX_ABSENT_IN_THE_BLEEDING_FAMILY, baro_off,
            "el barorreflejo común está apagado en estas familias y encendido con el mismo punto de consigna en "
            "las demás. Entre las apagadas está la ÚNICA familia cuyo mecanismo de enfermedad es la pérdida de "
            "volumen, que es donde la compensación de presión pesa más",
            {"fields": BAROREFLEX_FIELDS,
             "values": {field: matrix[field]["values"] for field in BAROREFLEX_FIELDS},
             "deficit_to_tone_gain": matrix["deficit_to_tone_gain"]["values"]},
            "Decisión docente: es la misma decisión que la anterior, porque el barorreflejo viaja en el mismo "
            "punto común; se nombra aparte porque su consecuencia clínica es otra."))

    # (6) y (7): la cadena ventilatoria.
    w_writers = tuple(sorted({family for family, entry in surface.items() if "W" in entry["disease_writes"]
                              or "W" in entry["core_writes"]}))
    if not w_writers:
        out.append(Finding(
            W_HAS_NO_WRITER, tuple(sorted(surface)),
            "ninguna familia, y ningún acoplamiento del núcleo, escribe el canal W en las diez corridas: la "
            "ventilación llega a la oxigenación por la capa derivada y no por su canal. El propio núcleo lo "
            "declara («guard only; no module writes W yet»); aquí queda medido",
            {"cases": len(per_case), "minutes": minutes,
             "W_moved": {key: "W" in run.moved for key, run in per_case.items()}},
            None))
    ventilatory = tuple(sorted({run.family for run in per_case.values()
                                if ("aux.mechanics_efficiency" in run.moved
                                    or "aux.central_availability" in run.moved)
                                and "read.spo2" not in run.moved}))
    if ventilatory:
        out.append(Finding(
            OXYGENATION_NOT_REACHED_BY_VENTILATION, ventilatory,
            "en estas familias el escritor mueve la eficiencia mecánica o la disponibilidad central y la SpO2 no "
            "se mueve NI UN PUNTO: el enlace hipoventilación -> oxigenación de la Enmienda 1 está en None en los "
            "seis perfiles comprometidos, así que la cadena que la migración describe (mecánica -> W -> PaCO2 -> "
            "SpO2) se corta antes de la oxigenación",
            {"field": "hypoventilation_oxygenation_transmission_fraction",
             "value_in_every_family": profile_matrix()["hypoventilation_oxygenation_transmission_fraction"]["values"],
             "per_case": {key: {"mechanics_moved": "aux.mechanics_efficiency" in run.moved,
                                "availability_moved": "aux.central_availability" in run.moved,
                                "spo2_moved": "read.spo2" in run.moved,
                                "rr_moved": "read.respiratory_rate" in run.moved}
                          for key, run in per_case.items() if run.family in ventilatory}},
            "Decisión docente ya abierta y NO tomada (FD-NEW-1, región f ∈ (0; 0,060621] con R = 0,8 declarado, "
            "ningún testigo elegido): adoptar una fracción de transmisión es elegir una magnitud clínica y aquí "
            "no se elige."))

    # (8): la capa, no la fisiología.
    if rsf._bundle_profile("una_cadena_que_la_capa_no_conoce") == rsf._bundle_profile("upper"):
        out.append(Finding(
            UNKNOWN_POINT_READS_AS_UPPER, tuple(sorted(rsf.ADAPTERS)),
            "un nombre de punto que la capa no conoce NO falla cerrado: ``_bundle_profile`` lo lee como la "
            "esquina superior de la región y ``_point_index`` devuelve el último punto de cada tramo, así que "
            "una errata selecciona el testigo ALTO de todas las magnitudes en vez de ser rechazada. Es un "
            "defecto de la capa de la Fase 3, no del núcleo, y no afecta a ninguna corrida que nombre "
            "``runtime_shadow_families.COMMITTED``",
            {"points_declared": rsf.POINTS + (rsf.COMMITTED,),
             "unknown_reads_as": "upper",
             "point_index_of_unknown": rsf._point_index("una_errata", (1, 2, 3))},
            None))

    # (9): fisiología común que ninguna familia lee.
    unread = tuple(sorted(name for name, row in matrix.items() if row["classification"] == SHARED_UNSET))
    if unread:
        out.append(Finding(
            COMMON_FIELDS_NO_FAMILY_READS, tuple(sorted(surface)),
            "campos del perfil común que están en None en las seis familias certificadas: el mecanismo existe en "
            "el núcleo, está probado, y ninguna familia lo lee. No es un defecto; es la medida de cuánta "
            "fisiología común sigue sin entrada",
            {"fields": unread, "count": len(unread)},
            None))
    return tuple(out)


# -- Las decisiones que la consolidación abre y este módulo NO toma --------------------------------------------

OPEN_DECISIONS = {
    "FAM-D1": {
        "question": "¿La hemorragia digestiva pasa al punto común de referencia, o se declara que corre el perfil "
                    "del cierre a propósito?",
        "why": "Las cinco familias no hemorrágicas corren el mismo punto; GI corre el del cierre. El punto se "
               "derivó de los paquetes de GI.",
        "options": ("A · mover GI al punto común", "B · declarar la diferencia y conservarla",
                    "C · mover sólo los mecanismos que hoy están en None en GI"),
        "cost": "A y C no son «añadir campos»: el núcleo rechaza el barorreflejo del punto común mientras GI "
                "conserve su término de presión relativa («the baroreflex and the relative-pressure term are never "
                "active together», P2J-4), de modo que hay que RETIRAR la señal de presión con la que hoy se "
                "compone la frecuencia cardíaca de GI. Medido: hecho el intercambio, la FC de GI cambia y la "
                "pérdida de volumen no. A y C mueven la presión, la FC, el lactato y la consciencia de la única familia con autoridad "
                "viva de desarrollo, de la que cuelgan GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1, las concesiones "
                "publicadas de presión y de norepinefrina, el golden de GI y los registros sellados de la etapa "
                "3B; exigen una certificación nueva del núcleo y una revisión docente de trayectorias. B no "
                "cuesta nada ejecutable y deja «mecanismo común» sin implicar «mismo número».",
        "blocks": "la promoción de cualquier mecanismo común a autoridad en más de una familia",
    },
    "FAM-D2": {
        "question": "¿El agua pulmonar que escribe el síndrome coronario agudo transmite al intercambio gaseoso, "
                    "o L es allí una observación declarada?",
        "why": "ACS escribe L y su perfil no declara el acoplamiento L -> G; edema y embolia lo declaran. Asthma "
               "declara el lector y no escribe L.",
        "options": ("A · declarar la ganancia también en ACS (magnitud clínica nueva)",
                    "B · declarar que en ACS L es observación y no vía",
                    "C · separar el canal: congestión observada y congestión transmisora"),
        "cost": "A NO es un campo: el núcleo rechaza la ganancia L -> G sin el mapeo de oxigenación completo de "
                "P2O-1 («the lung-water coupling to gas exchange needs the oxygenation mapping of G»), así que son "
                "TRES magnitudes clínicas y ninguna evidencia del repositorio las identifica para ACS. Medido: con "
                "el mapeo completo copiado de edema, la misma agua pulmonar de ACS sí baja la SpO2. B es gratis y "
                "deja el mismo canal común con dos significados. C es un cambio de arquitectura del núcleo y mueve "
                "su digesto.",
        "blocks": "cualquier afirmación de que la congestión es un mecanismo común consolidado",
    },
    "FAM-D3": {
        "question": "¿Se enciende la fisiología ácido-base común en la hemorragia digestiva?",
        "why": "Sus tres campos están en None sólo en GI; la carga ácida metabólica vale idénticamente 0 ahí.",
        "options": ("A · encenderla con el punto común", "B · dejarla apagada y declararlo"),
        "cost": "A son tres magnitudes clínicas y mueve el golden de GI; medido: declaradas, la carga ácida de GI "
                "deja de ser 0. Además es prerrequisito de otros lectores comunes: el núcleo exige la fisiología "
                "ácido-base de P2K-2 para componer el impulso respiratorio con el impulso hipoxémico o con la "
                "disponibilidad central. B es gratis.",
        "blocks": "que el impulso respiratorio por acidosis se lea como común",
    },
    "FAM-D4": {
        "question": "¿Se adopta una fracción de transmisión hipoventilación -> oxigenación?",
        "why": "Sin ella la SpO2 no se mueve ni un punto en asma ni en opioide, que son las dos familias cuya "
               "migración describe precisamente esa cadena.",
        "options": ("A · adoptar un punto de la región declarada", "B · seguir sin adoptarla"),
        "cost": "A es elegir una magnitud clínica dentro de FD-NEW-1 y exige revisión docente de trayectorias; su "
                "efecto medido fuera de la región es grande (SpO2 25,2 % a 60 min a transmisión completa, "
                "FD-P3-116). B deja dos familias sin ninguna consecuencia oxigenatoria.",
        "blocks": "que la cadena respiratoria común se declare completa",
    },
}


# -- El registro: cada cifra se recalcula en la prueba ----------------------------------------------------------

def measure(minutes: int = HORIZON_MIN) -> dict:
    """Todo lo medido, en una sola lectura reproducible."""
    matrix = profile_matrix()
    surface = write_surface(minutes)
    per_case = runs(minutes)
    classes = {}
    for row in matrix.values():
        classes[row["classification"]] = classes.get(row["classification"], 0) + 1
    return {
        "module_version": MODULE_VERSION,
        "minutes": minutes,
        "families": tuple(sorted(rsf.ADAPTERS)),
        "cases": len(per_case),
        "live_families": tuple(sorted(family for family, adapter in rsf.ADAPTERS.items() if adapter.live)),
        "profile_fields": len(matrix),
        "profile_classes": classes,
        "profile_splits": profile_splits(),
        "write_surface": surface,
        "coupling_matrix": {name: {"exercised_by": row["exercised_by"],
                                   "arrival_only_in": row["arrival_only_in"]}
                            for name, row in coupling_matrix(minutes).items()},
        "findings": tuple(finding.code for finding in findings(minutes)),
        "open_decisions": tuple(sorted(OPEN_DECISIONS)),
    }


#: Lo medido el 2026-12-21 sobre el candidato 281098f, con el horizonte de 60 minutos. La prueba lo recalcula
#: entero: si el núcleo o un adaptador cambian, la prueba cae y este registro no puede quedar viejo.
MEASURED = {
    "families": 6,
    "cases": 10,
    "live_families": ("gi_bleed", "opioid"),
    "profile_fields": 76,
    "shared_identical": 44,
    "shared_unset_in_every_family": 16,
    "split_across_families": 16,
    #: Las cuatro particiones, por el conjunto de familias en el que el campo está activo.
    "splits": {
        ("acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"): 8,
        ("acs", "asthma", "opioid", "pulmonary_edema", "pulmonary_embolism"): 4,
        ("asthma", "pulmonary_edema", "pulmonary_embolism"): 3,
        ("asthma", "opioid"): 1,
    },
    #: Qué canal común se le atribuye al MÓDULO DE ENFERMEDAD de cada familia, y por qué ruta no-canal actuó.
    #: GI aparece en V porque el integrador atribuye a su módulo el delta de su ``BloodFlow``: la ruta es la sangre.
    "disease_writes": {
        "acs": ("L", "P"),
        "asthma": (),
        "gi_bleed": ("V",),
        "opioid": (),
        "pulmonary_edema": ("L",),
        "pulmonary_embolism": ("G", "P"),
    },
    "routes": {
        "acs": (),
        "asthma": ("mechanics",),
        "gi_bleed": ("blood",),
        "opioid": ("availability",),
        "pulmonary_edema": (),
        "pulmonary_embolism": (),
    },
    #: La autoridad del agua pulmonar declarada por un escritor de la familia, y cuánta agua genera de verdad.
    "lung_water_owner": {
        "acs": ("disease_module:acs-congestion",),
        "asthma": (),
        "gi_bleed": (),
        "opioid": (),
        "pulmonary_edema": ("disease_module:edema-congestion",),
        "pulmonary_embolism": ("disease_module:pe-lung-water",),
    },
    #: Genera agua pulmonar: ACS y edema. La embolia declara la autoridad y escribe 0.
    "lung_water_generated_is_zero": ("asthma", "gi_bleed", "opioid", "pulmonary_embolism"),
    #: Las once vías comunes que llegan a disparar, y CUÁNTAS de las seis familias las ejercen causalmente.
    #: El techo es 2: ninguna vía común la ejercen tres familias o más.
    #: Por familia: cuántas vías comunes comparte con otra familia, y cuántas ejerce ella sola.
    "per_family_shared_alone": {
        "acs": (2, 0), "asthma": (0, 1), "gi_bleed": (1, 4),
        "opioid": (0, 1), "pulmonary_edema": (2, 1), "pulmonary_embolism": (1, 0),
    },
    "pathways": 11,
    "exercise_ceiling": 2,
    "exercised_by_count": {
        "aux.central_availability <- central_availability": 1,
        "aux.lactate_excess_mmol_l <- lactate_kinetics": 1,
        "aux.mechanics_efficiency <- respiratory_mechanics": 1,
        "aux.metabolic_acid_burden <- acid_base": 0,
        "aux.sympathetic_drive <- sympathetic_drive": 2,
        "D <- oxygen_debt": 1,
        "G <- lung_water_gas_exchange": 1,
        "L <- lung_water_clearance": 2,
        "T <- vascular_tone": 2,
        "V <- plasma_refill": 1,
        "hb <- blood_composition": 1,
    },
    #: La capa de intervención: 20 clases de orden nombradas, 1 mapeada en las seis, 1 mapeada en una y hueco en
    #: otras dos, 15 huecos en toda familia que la nombra, y 3 escritores comunes que ningún adaptador construye.
    "order_kinds": 20,
    "mapped_in_every_family": ("oxygen",),
    "mapped_in_one_and_a_gap_in_others": ("fluid",),
    "never_mapped_anywhere": 15,
    "unmapped_common_writers": ("Crystalloid", "Norepinephrine", "PackedRedCells"),
    "delivery_gate": ("gi_bleed",),
    "findings": (SHARED_PATHWAY_CEILING, INTERVENTION_MAPPED_IN_ONE_AND_A_GAP_IN_OTHERS,
                 COMMON_WRITERS_NO_FAMILY_MAPS, L_WRITTEN_WITHOUT_READER, L_READER_WITHOUT_WRITER,
                 COMMON_POINT_NOT_CARRIED_BY_ITS_OWN_FAMILY, ACID_BASE_ABSENT_IN_ONE_FAMILY,
                 BAROREFLEX_ABSENT_IN_THE_BLEEDING_FAMILY, W_HAS_NO_WRITER,
                 OXYGENATION_NOT_REACHED_BY_VENTILATION, UNKNOWN_POINT_READS_AS_UPPER,
                 COMMON_FIELDS_NO_FAMILY_READS),
}


def report(minutes: int = HORIZON_MIN) -> str:
    """El cuadro medido, en texto, para una lectura humana. No decide nada."""
    matrix = profile_matrix()
    surface = write_surface(minutes)
    lines = [f"Consolidación de familias · {MODULE_VERSION} · horizonte {minutes} min",
             f"familias {len(surface)} · casos {sum(len(e['cases']) for e in surface.values())} · "
             f"campos del perfil común {len(matrix)}", ""]
    lines.append("SUPERFICIE DE ESCRITURA (lo que escribe el módulo de enfermedad / lo que escribe el núcleo)")
    for family, entry in surface.items():
        lines.append(f"  {family:20} enfermedad={entry['disease_writes'] or '()'} "
                     f"rutas={entry['routes'] or '()'} núcleo={entry['core_writes'] or '()'}")
    lines += ["", "POR FAMILIA: vía común compartida / ejercida ella sola"]
    for family, row in per_family_pathways(minutes).items():
        lines.append(f"  {family:20} compartidas={len(row['shared'])} sola={len(row['alone'])} "
                     f"sólo-llegada={len(row['arrival_only'])}")
        for name in row["alone"]:
            lines.append(f"      sola: {name}")
    lines += ["", "CAPA DE INTERVENCIÓN (mapeada / hueco declarado)"]
    for kind, row in intervention_matrix().items():
        lines.append(f"  {kind:26} mapeada={list(row['mapped_in'])} hueco={list(row['gap_in'])}")
    orphans = unmapped_common_writers()
    lines.append(f"  escritores comunes que ningún adaptador construye: {sorted(orphans)}")
    lines += ["", "VÍAS COMUNES: quién las EJERCE y dónde sólo se mueven por la llegada"]
    for name, row in coupling_matrix(minutes).items():
        lines.append(f"  {name:52} ejercen={list(row['exercised_by'])} "
                     f"llegada={list(row['arrival_only_in'])}")
    lines += ["", "PERFIL COMÚN"]
    counts: dict = {}
    for row in matrix.values():
        counts[row["classification"]] = counts.get(row["classification"], 0) + 1
    for name, count in sorted(counts.items()):
        lines.append(f"  {name:34} {count}")
    lines += ["", "PARTICIONES (campo activo sólo en ese conjunto)"]
    for key, names in profile_splits().items():
        lines.append(f"  {', '.join(key)}")
        for name in names:
            lines.append(f"      {name}")
    lines += ["", "HALLAZGOS"]
    for finding in findings(minutes):
        lines.append(f"  {finding.code}  {list(finding.families)}")
    lines += ["", "DECISIONES DOCENTES ABIERTAS (ninguna tomada aquí)"]
    for key, item in sorted(OPEN_DECISIONS.items()):
        lines.append(f"  {key}: {item['question']}")
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover - lectura manual
    print(report())
