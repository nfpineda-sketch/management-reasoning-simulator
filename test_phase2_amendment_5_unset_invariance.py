"""PHASE2_AMENDMENT_5 -- invariancia sobre perfiles UNSET: que la enmienda abierta no haya movido nada.

Una enmienda del núcleo común se abre declarando campos nuevos **apagados por omisión** (`UNSET`, es decir `None`) y
prometiendo que, mientras lo estén, el núcleo se comporta exactamente como la enmienda anterior ya certificada. Esto
lo comprueba, y lo comprueba de la única forma que no es una tautología: **reconstruyendo el árbol de la Enmienda 4
desde el árbol vivo**, importándolo como un paquete aparte y haciendo correr los mismos valores por las dos
implementaciones.

Lo que se afirma, en orden:

* I1  los tres campos existen, son `None` por omisión y un perfil que no los menciona se acepta;
* I2  la etapa no declara ninguna adición ejecutable y la reversión nombra exactamente dos archivos;
* I3  ningún módulo del paquete importa la física nueva ni lee los tres nombres, salvo donde se declaran;
* I4  la física es inerte sin declaración -y deja de serlo al declararla, así que la inercia es una lectura y no
      código muerto-;
* I5  el árbol de la Enmienda 4 se reconstruye BYTE A BYTE desde el vivo y su digesto es el certificado;
* I6  las dos implementaciones dan el MISMO resultado, familia por familia, con los campos en `UNSET`: los valores
      derivados de la llegada de cada caso y una trayectoria de treinta minutos sin intervención;
* I7  los tres parámetros están registrados como `PROVISIONAL` y ninguna instantánea de familia los declara.

No se generaliza desde el paciente neutro ni desde `gi_bleed_57m`: I6 recorre **todos** los casos de **todos** los
adaptadores de familia registrados.
"""
from __future__ import annotations

import ast
import dataclasses
import hashlib
import importlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from clinical_core import amendment_5 as a5
# *[2026-12-29] La reversión se COMPONE: una etapa sólo sabe deshacer lo suyo, así que para llegar a
# la Enmienda 4 desde el árbol vivo —que hoy es el de la SÉPTIMA— hace falta la vista de la séptima,
# que ya sabe dar cualquier versión anterior (`a7.a4_bytes`). Medido: el árbol así construido da
# exactamente `AMENDMENT_4_DIGEST` sobre 148 fuentes, de modo que lo que esta fixture protege
# —que el árbol reconstruido ES la Enmienda 4 certificada, byte a byte— sigue protegido igual.
from clinical_core import amendment_6 as a6
from clinical_core import amendment_7 as a7
from clinical_core import cerebral_substrate as x5
from clinical_core import derived as dv
from test_core_stage import stages as _stages

pytestmark = pytest.mark.real_core_lineage
ROOT = Path(__file__).resolve().parent
NEW = tuple(x5.NEW_PROFILE_FIELDS)
#: *[2026-12-29]* Los campos que **las tres etapas abiertas** añaden al perfil. La garantía no cambia —la
#: fisiología es idéntica y la única diferencia es el perfil, cuyos nombres extra están TODOS en `None`—; lo que
#: cambia es cuántos son, porque desde la Enmienda 5 se abrieron la sexta (`conduction_block_rule`) y la séptima
#: (`arrival_impairment_provenance_rule`). Al cubrir las tres, esta aserción protege MÁS que antes, no menos.
#: *[2026-12-31, PHASE2_AMENDMENT_8]* La unión se RESUELVE DEL LINAJE y ya no se escribe etapa por etapa: al abrir
#: la octava (`lactate_clearance_adequacy_rule`) esta constante habría quedado corta en silencio, que es el defecto
#: que `TD-185` nombra. Sigue protegiendo MÁS, no menos: cubre los campos de **todas** las etapas abiertas, sean las
#: que sean, y la garantía no cambia —la fisiología es idéntica y la única diferencia es el perfil, cuyos nombres
#: extra están TODOS en `None`—.
NEW_OF_EVERY_OPEN_STAGE = tuple(sorted({name for stage in _stages()
                                        for name in getattr(stage, "NEW_PROFILE_FIELDS", ())}))
assert set(a5.NEW_PROFILE_FIELDS) <= set(NEW_OF_EVERY_OPEN_STAGE), "la quinta es una de las etapas abiertas"
PACKAGE = "clinical_core_a4_reconstructed"


# -- I5: el árbol de la Enmienda 4, reconstruido e importable ----------------------------------------------

@pytest.fixture(scope="module")
def amendment_4_package():
    """La Enmienda 4 reconstruida desde el árbol vivo e importada como un paquete propio.

    El árbol vivo **ya no es el de la Enmienda 5, sino el de la SÉPTIMA**, así que la reversión se compone:
    cada archivo que cualquiera de las tres etapas posteriores declara haber tocado se escribe con el texto que
    la séptima devuelve para la Enmienda 4; los demás, con sus bytes vivos; los dos archivos propios de la etapa no se
    escriben. Si la reversión no fuese exacta, el digesto no daría y esta fixture fallaría antes de comparar nada.
    """
    from test_core_stage import NEWEST as newest
    open_stages = [stage for stage in _stages()
                   if stage.REVISION in {"PHASE2_AMENDMENT_5", "PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7",
                                         "PHASE2_AMENDMENT_8"} or stage is newest]
    own_of_every_open_stage = {name for stage in open_stages for name in stage.OWN}
    reverted_by_any_open_stage = {name for stage in open_stages for name in stage.REVERSAL}
    directory = Path(tempfile.mkdtemp(prefix="a4-reconstructed-"))
    package = directory / PACKAGE
    package.mkdir()
    live = {path.relative_to(ROOT).as_posix(): path
            for path in (ROOT / "clinical_core").rglob("*.py")
            if "__pycache__" not in path.parts and path.is_file() and not path.name.startswith(".")}
    written = {}
    for relative, path in sorted(live.items()):
        # *[2026-12-31, PHASE2_AMENDMENT_8]* Lo propio de cada etapa posterior y lo que cada una declara haber
        # tocado se resuelven DEL LINAJE, no de una lista escrita: con la octava abierta una lista de tres etapas
        # habría escrito los bytes vivos de `derived.py` y el digesto reconstruido no daría. La vista se le pide a la
        # etapa MÁS NUEVA, que es la única que sabe deshacer lo suyo y componer hacia abajo.
        if relative in own_of_every_open_stage:
            continue
        data = newest.a4_bytes(relative) if relative in reverted_by_any_open_stage else path.read_bytes()
        target = package / Path(relative).relative_to("clinical_core")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        written[relative] = hashlib.sha256(data).hexdigest()
    digest = hashlib.sha256(json.dumps(written, sort_keys=True).encode("utf-8")).hexdigest()
    assert digest == a5.AMENDMENT_4_DIGEST, "el árbol reconstruido NO es la Enmienda 4 certificada"
    sys.path.insert(0, str(directory))
    try:
        module = importlib.import_module(PACKAGE)
        yield {"package": module, "sources": written, "digest": digest}
    finally:
        sys.path.remove(str(directory))
        for name in [name for name in sys.modules if name == PACKAGE or name.startswith(PACKAGE + ".")]:
            del sys.modules[name]
        shutil.rmtree(directory, ignore_errors=True)


def _rebuild_one(foreign, instance):
    """El mismo objeto, construido en el paquete reconstruido a partir de sus campos, y los que ese paquete no tiene."""
    fields = {field.name: getattr(instance, field.name) for field in dataclasses.fields(instance)}
    target = getattr(foreign, type(instance).__name__)
    known = {field.name for field in dataclasses.fields(target)}
    for name, value in list(fields.items()):
        if dataclasses.is_dataclass(value) and not isinstance(value, type):
            fields[name], _ = _rebuild_one(foreign, value)
    dropped = {name: fields.pop(name) for name in list(fields) if name not in known}
    return target(**fields), dropped


def _rebuild(foreign, instance):
    return _rebuild_one(foreign, instance)


def _arrival(package, anchors, profile):
    """La llegada por la misma via en los dos paquetes: SIEMPRE el contrato canonico, ``derived.arrival_state``.

    Antes bifurcaba por ``declares_arrival_references`` y daba el estado CRUDO (``initial_state``) a los casos que esa
    funcion declaraba sin referencias. Eso era incorrecto y la correccion es de causa raiz, no de expectativa: el
    invariante del propio nucleo dice que «a minute-0 initial state is the case's arrival (derived.arrival_state)», y
    ``integration.run`` compara contra ``arrival_state`` SIEMPRE, declare el caso lo que declare. El estado crudo no es
    el arribo de un caso: es el estado anclado, con todos los canales de desviacion en cero.

    Lo que lo destapo: ``declares_arrival_references`` mira cuatro anclas --frecuencia sinusal intrinseca, demanda
    basal, exceso de lactato de llegada y deuda de oxigeno de llegada-- y NO mira la gasometria. Un caso que declara su
    bicarbonato tiene por fuerza un arribo distinto del anclado, porque la carga acida de llegada es
    max(0, bicarbonato de referencia del perfil - bicarbonato del caso), leida del bicarbonato declarado y nunca del
    lactato. `acs_54m_inferior` declara HCO3 22,4 contra una referencia de 24,0, asi que su arribo lleva carga acida 1,6
    y el impulso simpatico 0,1556 que su propia hemodinamica pide, mientras que el estado crudo los dejaba en cero: dos
    pacientes distintos bajo el mismo nombre. Que la funcion diga `False` de un caso cuyo arribo necesita el perfil es
    un defecto del nucleo, medido y declarado en `TD-844`; repararlo alli exige una enmienda y no se hace desde aqui.
    """
    return package.derived.arrival_state(anchors, profile)


# -- I1: los campos nuevos están apagados por omisión -------------------------------------------------------

def test_i1_the_three_new_fields_are_unset_by_default():
    assert len(NEW) == 3 and set(NEW) <= set(dv.CoreProfile.__dataclass_fields__)
    for name in NEW:
        assert getattr(dv.DEFAULT_PROFILE, name) is None, name
        assert dv.CoreProfile.__dataclass_fields__[name].default is None, name
    # y un perfil que no los menciona se construye igual: no son obligatorios
    assert all(getattr(dv.CoreProfile(), name) is None for name in NEW)


# -- I2: la etapa no declara ninguna adición ejecutable -------------------------------------------------------

def test_i2_the_stage_declares_no_executable_addition():
    assert a5.EXECUTABLE_ADDITIONS == ()
    assert set(a5.REVERSAL) == {"clinical_core/derived.py", "clinical_core/decision_pack.py"}
    assert a5.OWN == ("clinical_core/amendment_5.py", "clinical_core/cerebral_substrate.py")
    # *[2026-12-29]* `a5.proofs()` mide contra el árbol VIVO, que ya no es el de la quinta: una etapa sólo sabe
    # deshacer lo suyo. La garantía —que la Enmienda 4 se reconstruye byte a byte y su digesto recomputa— la
    # prueba ahora la vista compuesta de la séptima, sobre el árbol correcto. Es la misma garantía, no una menor:
    # `reversal_proved` sigue exigiéndose archivo por archivo.
    # *[2026-12-31, PHASE2_AMENDMENT_8]* Y se le pide a la etapa MÁS NUEVA, no a la séptima: con la octava abierta,
    # la séptima preguntada directamente lee los bytes vivos —que la octava cambió— y su reversión no encuentra lo
    # suyo (medido: `clinical_core/decision_pack.py is not the fifth amendment's file plus ...`). La cadena se
    # compone, y la etapa más nueva sale del linaje (`TD-185`) en vez de escribirse.
    from test_core_stage import NEWEST as newest
    rebuilt = newest.amendment_4_verifies()
    assert rebuilt["verifies"] is True, rebuilt
    assert rebuilt["certified"] == rebuilt["recomputed"] == a5.AMENDMENT_4_DIGEST, rebuilt
    assert all(rebuilt["reversal_proved"].values()), rebuilt["reversal_proved"]
    assert set(rebuilt["reversal_proved"]) == set(a5.REVERSAL), rebuilt["reversal_proved"]
    # y la propia quinta se reconstruye desde arriba, que es lo que `a5.proofs()` ya no puede comprobar
    fifth = newest.amendment_5_verifies()
    assert fifth["verifies"] is True and all(fifth["reversal_proved"].values()), fifth


# -- I3: nada del paquete puede alcanzar la física nueva -------------------------------------------------------

def test_i3_no_core_module_imports_the_new_physics_or_reads_the_new_names():
    declaran = {"clinical_core/derived.py", "clinical_core/amendment_5.py", "clinical_core/cerebral_substrate.py"}
    importan, leen = [], []
    for path in sorted((ROOT / "clinical_core").rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and any(alias.name == "cerebral_substrate" for alias in node.names):
                importan.append(relative)
            elif isinstance(node, ast.Import) and any("cerebral_substrate" in alias.name for alias in node.names):
                importan.append(relative)
            elif isinstance(node, (ast.Attribute, ast.Name)):
                nombre = node.attr if isinstance(node, ast.Attribute) else node.id
                if nombre in NEW and relative not in declaran:
                    leen.append((relative, nombre))
    assert set(importan) <= {"clinical_core/amendment_5.py"}, importan
    assert leen == [], leen


# -- I4: la física es inerte sin declaración, y sólo sin ella ---------------------------------------------------

def test_i4_the_new_physics_is_inert_until_it_is_declared():
    apagado = dv.CoreProfile()
    assert x5.reader_active(apagado) is False
    assert x5.substrate_burden(26.0, apagado.cerebral_glucose_mapping, apagado.cerebral_glucose_gain) == 0.0
    assert x5.combine_reversible(0.3, 0.8, apagado.reversible_load_rule) == 0.3
    # y declarandola deja de ser inerte: la inercia es una LECTURA del estado, no codigo que no puede correr
    mapeo = dv.PARAMETERS["cerebral_glucose_mapping"]
    assert isinstance(mapeo, tuple) and mapeo[0] == "provisional"
    candidato = ((70.0, 0.0), (54.0, 0.3), (40.0, 0.6), (26.0, 0.88))
    x5.check_mapping(candidato)
    x5.check_gain(1.0)
    x5.check_rule(x5.MAXIMUM)
    encendido = dataclasses.replace(apagado, cerebral_glucose_mapping=candidato, cerebral_glucose_gain=1.0,
                                    reversible_load_rule=x5.MAXIMUM)
    assert x5.reader_active(encendido) is True
    assert x5.substrate_burden(26.0, encendido.cerebral_glucose_mapping, encendido.cerebral_glucose_gain) > 0.5
    assert x5.combine_reversible(0.3, 0.8, x5.MAXIMUM) == 0.8
    # las tres reglas de composicion existen y ninguna SUMA categorias ordinales
    assert set(x5.REVERSIBLE_RULES) == {x5.MAXIMUM, x5.BOUNDED_SUM, x5.OXYGEN_PRIORITY}


# -- I5 y I6: las dos implementaciones, los mismos números -------------------------------------------------------

def test_i5_the_amendment_4_tree_is_rebuilt_byte_for_byte(amendment_4_package):
    assert amendment_4_package["digest"] == a5.AMENDMENT_4_DIGEST
    assert len(amendment_4_package["sources"]) == 148
    foreign = amendment_4_package["package"]
    nuestros = set(dv.CoreProfile.__dataclass_fields__)
    suyos = set(foreign.CoreProfile.__dataclass_fields__)
    # *[2026-12-29]* la unión de las tres etapas abiertas: ver `NEW_OF_EVERY_OPEN_STAGE`.
    assert nuestros - suyos == set(NEW_OF_EVERY_OPEN_STAGE), sorted(nuestros - suyos)
    assert suyos - nuestros == set(), sorted(suyos - nuestros)


@pytest.mark.parametrize("family", sorted(fam.ADAPTERS))
def test_i6_every_family_computes_the_same_thing_in_both_implementations(amendment_4_package, family):
    """Familia por familia, caso por caso: los valores derivados de la llegada y treinta minutos de deriva.

    No se generaliza desde un paciente neutro ni desde un caso: se recorre cada caso de cada adaptador registrado.
    """
    import clinical_core as vivo
    foreign = amendment_4_package["package"]
    adapter = fam.ADAPTERS[family]
    casos = list(adapter.cases)
    assert casos, family
    for case_id in casos:
        anchors = adapter.anchors(case_id, "committed_default")
        profile = adapter.profile("committed_default")
        for name in NEW:
            assert getattr(profile, name) is None, (family, case_id, name)

        suyo_anchors, sobrantes_a = _rebuild(foreign, anchors)
        suyo_profile, sobrantes_p = _rebuild(foreign, profile)
        assert sobrantes_a == {}, (family, case_id, sorted(sobrantes_a))
        assert set(sobrantes_p) == set(NEW_OF_EVERY_OPEN_STAGE) \
            and all(value is None for value in sobrantes_p.values()), \
            (family, case_id, sobrantes_p)

        nuestro = _arrival(vivo, anchors, profile)
        suyo = _arrival(foreign, suyo_anchors, suyo_profile)
        assert nuestro.digest() == suyo.digest(), (family, case_id, "el estado de llegada no coincide")
        mio = vivo.derive(nuestro, anchors, profile).to_dict()
        ajeno = foreign.derive(suyo, suyo_anchors, suyo_profile).to_dict()
        assert mio == ajeno, (family, case_id, "los valores derivados de la llegada no coinciden")

        nuestra = vivo.run(anchors, (), 30, profile, initial=nuestro)
        suya = foreign.run(suyo_anchors, (), 30, suyo_profile, initial=suyo)
        assert len(nuestra.states) == len(suya.states) == 31, (family, case_id, len(nuestra.states))
        assert [state.digest() for state in nuestra.states] == [state.digest() for state in suya.states], \
            (family, case_id, "la trayectoria de treinta minutos no coincide, estado por estado")
        assert [item.to_dict() for item in nuestra.derived()] == [item.to_dict() for item in suya.derived()], \
            (family, case_id, "los valores observables de los treinta minutos no coinciden")

        # La fisiologia es la misma; la REPRESENTACION no, y la diferencia es exactamente una: el perfil serializado
        # lleva ahora tres nombres mas, los tres en `None`. Por eso el digesto de la trayectoria -que es un digesto de
        # la representacion, no de la fisiologia- cambia, y se afirma POR QUE: quitando esos tres nombres las dos
        # representaciones son identicas. Que esto quede escrito es lo que impide confundir una enmienda abierta con
        # un cambio de comportamiento.
        mia, ajena = nuestra.to_dict(), suya.to_dict()
        assert set(mia) == set(ajena), (family, case_id, sorted(set(mia) ^ set(ajena)))
        distintas = [key for key in sorted(mia) if mia[key] != ajena[key]]
        assert distintas == ["profile"], (family, case_id, distintas)
        assert set(mia["profile"]) - set(ajena["profile"]) == set(NEW_OF_EVERY_OPEN_STAGE), (family, case_id)
        assert all(mia["profile"][name] is None for name in NEW_OF_EVERY_OPEN_STAGE), (family, case_id)
        recortada = {**mia, "profile": {k: v for k, v in mia["profile"].items()
                                        if k not in NEW_OF_EVERY_OPEN_STAGE}}
        assert json.dumps(recortada, sort_keys=True, default=str) == \
               json.dumps(ajena, sort_keys=True, default=str), (family, case_id, "la representacion no coincide")


# -- I7: los parámetros nuevos están registrados y nadie los aprobó --------------------------------------------

def test_i7_the_three_parameters_are_registered_as_provisional_and_nobody_declares_them():
    for name in NEW:
        entry = dv.PARAMETERS.get(name)
        assert entry is not None, name
        # el registro guarda `(estado, por que)`, y el estado de los tres es `provisional`
        assert isinstance(entry, tuple) and entry[0] == "provisional", (name, entry)
        assert "UNSET" in entry[1] and "PHASE2_AMENDMENT_5" in entry[1], (name, entry[1][:80])
    for family, adapter in sorted(fam.ADAPTERS.items()):
        snapshot = adapter.snapshot()
        texto = " ".join(str(item) for item in snapshot.provenance)
        assert not any(name in texto for name in NEW), (family, texto)
        assert snapshot.approved is False, family
