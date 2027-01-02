"""La etapa más nueva del núcleo, resuelta desde el linaje y no escrita por su nombre (TD-185).

EL PROBLEMA QUE CIERRA. Cada enmienda del núcleo trae un módulo de etapa —`clinical_core.amendment_1`, `_2`, `_3`,
`_4`— y las pruebas que leen «la etapa más nueva» lo nombraban por su nombre. Al certificar la Enmienda 4 hubo que
editar setenta importaciones una a una, y la Enmienda 5 obligaría a repetirlo entero. El alias que usaban casi todas
ya decía lo que querían decir: `as newest`. Les importa que sea **la más nueva**, no que sea la cuarta.

QUÉ ES. Una indirección: `NEWEST` es el módulo de etapa que el linaje certificado declara como reversión de su
miembro activo (`runtime_shadow.CORE_LINEAGE[-1]`). Una prueba que escribía

    from clinical_core import amendment_4 as newest

escribe ahora

    from test_core_stage import NEWEST as newest

y sigue sirviendo igual para las dos cosas que se le piden: la vista del árbol (`chain`, `tree`, `closure_view`,
`*_verifies`, `*_digest_now`) y las constantes propias de la etapa más nueva (`OWN`, `REVERSAL`, `REVISION`,
`TUPLES_ADDED`).

CÓMO QUEDA VINCULADA AL LINAJE, Y CÓMO FALLA. La resolución no se conforma con importar lo que el linaje nombra:
comprueba que el módulo importado **sea** el de ese miembro y nada más, por tres vínculos que el propio módulo de
etapa declara, y **falla explícitamente** —`StageResolutionError`, al importar, nombrando lo que no cuadra— en vez de
entregar una etapa que no sea la del candidato:

    1. el módulo se nombra a sí mismo entre sus fuentes (`OWN` contiene su propio archivo);
    2. su `PREDECESSOR` es el miembro anterior del linaje (`CORE_LINEAGE[-2].version_id`), es decir ocupa la posición
       exacta que el linaje le da;
    3. su `RECORD` es el registro que el linaje le atribuye a ese miembro.

Lo que **no** comprueba, a propósito: que la compuerta de linaje esté en verde. El digesto del núcleo activo lo
verifica `runtime_shadow_evidence.core_lineage_verdict()`, y exigirlo aquí dejaría sin correr, durante la
certificación de un sucesor, las mismas pruebas que esa certificación necesita. La indirección responde «cuál es la
etapa del candidato»; la compuerta responde «si ese candidato está certificado». Son dos preguntas y siguen separadas.

QUÉ NO ES, y la trampa que no repite. **No renombra ninguna constante.** `OWN`, `REVERSAL`, `REVISION` y
`TUPLES_ADDED` son constantes DE una etapa, no vistas del árbol: repuntarlas con una sustitución ancha cambia lo que
la prueba afirma, y en este mismo ciclo hubo que revertir cuatro archivos por eso. Esto sólo cambia **de qué módulo
sale** el mismo objeto.

QUIÉN NO LA USA, a propósito. Una prueba que afirma algo sobre una etapa **concreta** —su digesto, su estado de
certificación, su posición en el linaje, o que un mecanismo existe sólo en los archivos de su propia etapa— tiene
que seguir nombrándola: con la indirección esa afirmación se volvería una tautología. La guarda de
`test_phase2_amendment_3_lineage.py` lleva la lista, con el motivo de cada una.

Vive en la capa de pruebas (prefijo `test_`) porque es la que el aislamiento de la Fase 3 admite para leer la
sombra: ningún módulo del runtime importa esto, y esto no importa ningún módulo del runtime salvo el puente
declarado.
"""
from __future__ import annotations

import functools
import importlib
import pathlib

import runtime_shadow as _shadow


class StageResolutionError(RuntimeError):
    """El linaje y el módulo de etapa no cuadran. Falla cerrado: nadie recibe una etapa que no sea la del candidato."""


def _repository_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent


def _resolve(lineage=None):
    """El miembro activo del linaje y su módulo de etapa, comprobando que sean el mismo (ver la cabecera)."""
    members = tuple(_shadow.CORE_LINEAGE if lineage is None else lineage)
    if not members:
        raise StageResolutionError("the certified lineage is empty: there is no active core to read a stage from")
    active = members[-1]
    if not getattr(active, "reversal", None):
        raise StageResolutionError(
            f"the active lineage member {active.version_id!r} declares no stage module (reversal): the closure is "
            f"not an amendment, and a member without one cannot answer 'which stage is the newest'")
    try:
        module = importlib.import_module(active.reversal)
    except ImportError as error:                                      # pragma: no cover - sólo si el árbol se rompe
        raise StageResolutionError(
            f"the lineage names {active.reversal!r} as the stage of {active.version_id!r} and it cannot be "
            f"imported: {error}") from error
    own = getattr(module, "OWN", None)
    if not own:
        raise StageResolutionError(
            f"{active.reversal!r} declares no OWN: a stage module names its own sources, and without that there is "
            f"nothing tying it to the lineage member {active.version_id!r}")
    expected_file = active.reversal.replace(".", "/") + ".py"
    if expected_file not in tuple(own):
        raise StageResolutionError(
            f"{active.reversal!r} does not name itself among its own sources ({expected_file!r} missing from OWN): "
            f"it is not the stage of {active.version_id!r}")
    predecessor = getattr(module, "PREDECESSOR", None)
    expected_parent = members[-2].version_id if len(members) >= 2 else None
    known = {member.version_id for member in members}
    if expected_parent is not None and predecessor in known and predecessor != expected_parent:
        # Nombra a OTRO miembro del linaje: eso es una posición equivocada y se dice así.
        raise StageResolutionError(
            f"{active.reversal!r} declares PREDECESSOR {predecessor!r} but the lineage puts {active.version_id!r} "
            f"after {expected_parent!r}: the stage module does not occupy the position the lineage gives it")
    # Medido el 2026-12-20: `clinical_core.amendment_1` nombra a su predecesor `P2X-1A`, el identificador de decisión
    # del cierre, y no `PHASE2_CLOSURE`. Una etapa puede, por tanto, escribir a su predecesor en su propia
    # nomenclatura, y entonces esta comprobación no puede compararlo: lo que sí detecta —y es lo que importa— es que
    # no esté nombrando a un miembro DISTINTO del que el linaje le pone delante. El límite se declara en vez de
    # convertirse en una regla que obligaría a reescribir módulos sellados.
    record = getattr(module, "RECORD", None)
    if record is not None and getattr(active, "record", None):
        relative = pathlib.Path(record)
        try:
            relative = relative.resolve().relative_to(_repository_root())
        except ValueError:                                            # pragma: no cover - rutas fuera del árbol
            pass
        if relative.as_posix() != active.record:
            raise StageResolutionError(
                f"{active.reversal!r} points at the record {relative.as_posix()!r} and the lineage attributes "
                f"{active.record!r} to {active.version_id!r}: the stage module and the lineage name different records")
    return active, module


ACTIVE, NEWEST = _resolve()
#: El nombre del módulo de etapa del miembro activo, p. ej. "clinical_core.amendment_4".
NEWEST_NAME = ACTIVE.reversal
#: El identificador de versión del miembro activo, para quien necesite nombrarlo sin escribirlo.
NEWEST_VERSION = ACTIVE.version_id


def stages() -> tuple:
    """Todas las etapas de enmienda del linaje certificado, de la más antigua a la más nueva.

    El cierre histórico no declara reversión —no es una enmienda, es el punto de partida— y queda fuera. Resolver la
    lista desde el linaje es justamente el punto: una lista escrita como ``[a1, a2, a3, newest]`` PIERDE una etapa en
    silencio en cuanto llega una más nueva. Medido el 2026-12-21: al pasar PHASE2_AMENDMENT_5 a ser la más nueva, la
    adición ejecutable que declara la cuarta enmienda (``chronotropic_reserve.py``) desapareció de la cuenta de
    `test_phase2_closure`, que la daba por incluida porque la cuarta ERA `newest`. Es el defecto que nombra TD-185.
    """
    resolved = []
    for index, entry in enumerate(_shadow.CORE_LINEAGE):
        if not entry.reversal:
            continue
        resolved.append(_resolve(_shadow.CORE_LINEAGE[:index + 1])[1])
    return tuple(resolved)


def own_of_stages_after(version_id: str) -> tuple:
    """Los archivos propios de **cada** etapa del linaje posterior a la nombrada, de la más antigua a la más nueva.

    *[2026-12-31, `TD-901`]* Para qué: la vista de un árbol anterior ENSANCHA el `OWN` de esa etapa con los archivos
    de las etapas de encima, para que su listado los oculte. Mientras hubo exactamente una etapa por encima, una
    prueba podía comparar lo añadido con `NEWEST.OWN` y acertaba. Con DOS por encima —medido al abrir
    `PHASE2_AMENDMENT_8` sobre la séptima— `a6.OWN` pasa a llevar seis archivos: los dos suyos, los dos de la
    séptima y los dos de la octava, y la comparación contra la etapa más nueva falla diciendo que la vista añadió lo
    que no debía, cuando añadió exactamente lo que debía.

    Se resuelve desde el linaje y no desde una constante escrita, por la misma razón que `stages()`: una tercera
    etapa por encima no obliga a tocar nada. Una versión que no es miembro falla cerrado.
    """
    names = [item.REVISION for item in stages()]
    if version_id not in names:
        raise LookupError(f"{version_id!r} is not an amendment stage of the certified lineage: {names}")
    # El `OWN` de una etapa se LEE DEL ESTADO DE IMPORTACIÓN y no del vivo: bajo la fixture de un árbol anterior las
    # etapas de encima tienen el suyo ENSANCHADO —es precisamente lo que esta ayuda sirve para comprobar—, así que
    # leerlo vivo devolvería el ensanchado y la comprobación se volvería circular. Medido al abrir la octava etapa.
    return tuple(name for revision in names[names.index(version_id) + 1:] for name in _OWN_AT_IMPORT[revision])


#: El `OWN` de cada etapa tal como está EN DISCO, capturado al importar este módulo y antes de que ninguna fixture
#: ensanche nada. ``own_of_stages_after`` lo lee de aquí; ver allí por qué no puede leer el vivo.
_OWN_AT_IMPORT: dict = {item.REVISION: tuple(item.OWN) for item in stages()}


def through_the_newest(name: str, *args):
    """Lo que un ancestro responde, leído A TRAVÉS de la etapa más nueva, aunque ella no exponga ese nombre.

    *[2026-12-30, `TD-860`]* Cada etapa expone la reconstrucción de **su predecesora** (`PHASE2_AMENDMENT_7` trae
    `a6_text`) y, además, las de más atrás que su predecesora le pasa (`PHASE2_AMENDMENT_6` trae `a1_text`, que compone
    hacia abajo). La séptima **no** vuelve a exponer `a1_text`, y tres arneses la pedían a `NEWEST` directamente:
    `AttributeError`, y con él las fallas de `test_amendment_2_scale_audit`, `test_terminal_amendment_design` y
    `test_shadow_resolution`. No es reparable en `clinical_core/`, que está protegido, y tampoco hace falta: el
    contrato de etapa (`test_la_indireccion_no_renombra_ninguna_constante`) no incluye `a1_text`.

    Así que la cadena se compone **aquí**, que es donde vive la indirección, y de la única forma que no envejece: se
    busca la etapa MÁS NUEVA que sí expone el nombre y se envuelve en el `_through` de cada etapa por encima de ella,
    de la más antigua a la más nueva, de modo que la más nueva queda por fuera. Pedirle a un ancestro directamente
    leería los bytes vivos —que las etapas de encima cambiaron— y su reversión no encontraría nada.

    Cuando llegue una octava etapa que tampoco exponga el nombre, esto sigue valiendo sin tocarse: la lista de etapas
    sale del linaje (`stages()`), no de una constante escrita.
    """
    cadena = stages()
    for indice in range(len(cadena) - 1, -1, -1):
        if hasattr(cadena[indice], name):
            duena, encima = cadena[indice], cadena[indice + 1:]
            break
    else:
        raise AttributeError(f"ninguna etapa del linaje expone {name!r}: {[m.__name__ for m in cadena]}")
    llamada = functools.partial(getattr(duena, name), *args)
    for etapa in encima:                      # de la más antigua a la más nueva: la más nueva acaba por fuera
        llamada = functools.partial(etapa._through, llamada)
    return llamada()


def anchor_fields_as_before(patch) -> None:
    """Las anclas como las tenía todo árbol anterior a la etapa que añadió un campo de anclas.

    El ocultamiento pertenece a la etapa que AÑADIÓ el campo, no a la que resulte ser la más nueva: escrito como
    ``newest._hide_the_anchor_field`` la llamada se rompe en cuanto la etapa más nueva añade campos de otra clase
    (medido el 2026-12-21 con PHASE2_AMENDMENT_5, que añade campos de perfil y ningún ancla). Se resuelve por el
    linaje, y el alcance es explícito: SÓLO las etapas que declaran ``NEW_ANCHOR_FIELD``, cada una con su propia
    función, y exactamente una por etapa. Una etapa de anclas sin esa función falla cerrado, para que el campo no
    quede a la vista por no encontrar quien lo oculte.
    """
    anchor_stages = tuple(item for item in stages() if getattr(item, "NEW_ANCHOR_FIELD", None))
    if not anchor_stages:
        raise StageResolutionError(
            "no stage of the certified lineage declares NEW_ANCHOR_FIELD: there is no anchor to hide, and a caller "
            "asking for 'the anchors as they were' would silently get the live ones")
    for item in anchor_stages:
        found = tuple(sorted(name for name, value in vars(item).items()
                             if name.startswith("_hide_the_") and name.endswith("_field") and callable(value)))
        if len(found) != 1:
            raise StageResolutionError(
                f"{item.REVISION} declares the anchor field {item.NEW_ANCHOR_FIELD!r} and {len(found)} functions that "
                f"could hide it ({found}): a stage hides its own additions with exactly one")
        getattr(item, found[0])(patch)


def stage(version_id: str):
    """El módulo de etapa de un miembro del linaje nombrado por su versión, para una prueba que compare etapas.

    El cierre histórico no declara reversión —no es una enmienda, es el punto de partida—, así que pedir su módulo
    de etapa falla cerrado en vez de devolver nada.
    """
    for index, entry in enumerate(_shadow.CORE_LINEAGE):
        if entry.version_id == version_id:
            if not entry.reversal:
                raise LookupError(f"{version_id!r} declares no stage module: it is the closure, not an amendment")
            return _resolve(_shadow.CORE_LINEAGE[:index + 1])[1]
    raise LookupError(f"{version_id!r} is not a member of the certified lineage")


# -- la indirección verifica su propia promesa ------------------------------------------------------------------
import sys          # noqa: E402  (el módulo es primero una indirección y después sus pruebas)
import types        # noqa: E402

import pytest       # noqa: E402


def test_la_etapa_mas_nueva_sale_del_linaje_y_no_de_una_constante_escrita():
    """Lo que TD-185 cierra: que nadie tenga que editar esto cuando se certifique la enmienda siguiente."""
    import ast
    import importlib
    import runtime_shadow as shadow
    activo = shadow.CORE_LINEAGE[-1]
    assert NEWEST is importlib.import_module(activo.reversal)
    assert NEWEST_NAME == activo.reversal and NEWEST_VERSION == activo.version_id and ACTIVE is activo
    # y lo que lo hace una indirección: ningún import de este módulo nombra una etapa (la prosa la nombra como
    # ejemplo de lo que sustituye, el código no; por eso se lee el árbol de sintaxis y no el texto)
    arbol = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
    importados = [node.module or "" for node in ast.walk(arbol) if isinstance(node, ast.ImportFrom)]
    importados += [alias.name for node in ast.walk(arbol) if isinstance(node, ast.Import) for alias in node.names]
    assert not any("amendment" in name for name in importados), importados


def test_la_indireccion_no_renombra_ninguna_constante():
    """La trampa que no repite: `OWN`, `REVERSAL` y `REVISION` son constantes DE la etapa y salen intactas, con su
    tipo y su contenido. Esto sólo cambia de qué módulo salen."""
    for nombre in ("OWN", "REVERSAL", "REVISION", "TUPLES_ADDED", "CORE_DIR", "RECORD", "PREDECESSOR"):
        assert hasattr(NEWEST, nombre), nombre
    propio = NEWEST_NAME.replace(".", "/") + ".py"
    assert propio in NEWEST.OWN, (propio, NEWEST.OWN)      # la etapa se nombra a sí misma entre sus fuentes
    assert isinstance(NEWEST.REVERSAL, dict) and NEWEST.REVERSAL, "la reversión es el mapa de vuelta, no un nombre"


def test_la_lista_de_etapas_sale_del_linaje_y_no_pierde_ninguna():
    """El control del defecto que motivó `stages()`: una etapa del linaje no puede quedar fuera de la cuenta."""
    resolved = stages()
    con_etapa = tuple(member for member in _shadow.CORE_LINEAGE if member.reversal)
    assert len(resolved) == len(con_etapa) >= 5, (len(resolved), len(con_etapa))
    assert tuple(item.REVISION for item in resolved) == tuple(member.version_id for member in con_etapa)
    assert resolved[-1] is NEWEST
    # y el cierre histórico, que no es una enmienda, no aparece como etapa
    assert all(item.REVISION != "PHASE2_CLOSURE" for item in resolved)


def test_la_lista_de_etapas_sigue_al_linaje_cuando_este_crece():
    """Control negativo: con un miembro más, la lista lo incluye sin tocar este módulo. Una lista escrita no lo haría."""
    con_etapa = [member for member in _shadow.CORE_LINEAGE if member.reversal]
    assert [item.REVISION for item in stages()] == [m.version_id for m in con_etapa]
    # el miembro que el linaje pone al final es el que `NEWEST` resuelve, y ningún literal lo decide
    assert NEWEST_VERSION == _shadow.CORE_LINEAGE[-1].version_id


def test_las_anclas_de_antes_solo_las_oculta_la_etapa_que_las_anadio():
    """El alcance de la exención por forma: SÓLO las etapas que declaran un campo de anclas, y una función cada una."""
    anchor_stages = [item for item in stages() if getattr(item, "NEW_ANCHOR_FIELD", None)]
    assert anchor_stages, "ninguna etapa declara un ancla: la ayuda ya no mediría lo que dice"
    for item in anchor_stages:
        found = [name for name, value in vars(item).items()
                 if name.startswith("_hide_the_") and name.endswith("_field") and callable(value)]
        assert len(found) == 1, (item.REVISION, found)
    # y oculta exactamente ese campo: ni más campos de anclas ni ninguno del perfil
    from clinical_core import state as _state, tone_domain as x1
    from clinical_core import derived as _dv
    before_anchors = set(_state.Anchors.__dataclass_fields__)
    before_profile = set(_dv.CoreProfile.__dataclass_fields__)
    patcher = x1._Patcher()
    try:
        anchor_fields_as_before(patcher)
        assert before_anchors - set(_state.Anchors.__dataclass_fields__) == {
            item.NEW_ANCHOR_FIELD for item in anchor_stages}
        assert set(_dv.CoreProfile.__dataclass_fields__) == before_profile, \
            "ocultar un ancla no puede ocultar de paso un campo del perfil"
    finally:
        patcher.restore()
    assert set(_state.Anchors.__dataclass_fields__) == before_anchors


def test_una_etapa_de_anclas_sin_su_ocultador_falla_cerrado():
    """Control negativo: la ayuda no puede devolver las anclas vivas en silencio."""
    impostor = types.ModuleType("etapa_sin_ocultador")
    impostor.REVISION = "PHASE2_AMENDMENT_99"
    impostor.NEW_ANCHOR_FIELD = "un_ancla_inventada"
    real = stages
    try:
        # sólo el impostor: así ninguna etapa real se toca y lo que se mide es la negativa, no un efecto colateral
        globals()["stages"] = lambda: (impostor,)
        with pytest.raises(StageResolutionError) as error:
            anchor_fields_as_before(object())
        assert "PHASE2_AMENDMENT_99" in str(error.value) and "0 functions" in str(error.value)
        # y dos ocultadores tampoco valen: una etapa oculta lo suyo con exactamente una función
        impostor._hide_the_first_field = lambda patch: None
        impostor._hide_the_second_field = lambda patch: None
        with pytest.raises(StageResolutionError) as error:
            anchor_fields_as_before(object())
        assert "2 functions" in str(error.value)
        # sin ninguna etapa de anclas, tampoco devuelve las vivas en silencio
        globals()["stages"] = lambda: ()
        with pytest.raises(StageResolutionError) as error:
            anchor_fields_as_before(object())
        assert "NEW_ANCHOR_FIELD" in str(error.value)
    finally:
        globals()["stages"] = real


def test_una_etapa_anterior_se_pide_por_su_version_y_lo_que_no_es_miembro_falla_cerrado():
    import runtime_shadow as shadow
    con_etapa = [entry for entry in shadow.CORE_LINEAGE if entry.reversal]
    assert len(con_etapa) >= 2 and len(con_etapa) < len(shadow.CORE_LINEAGE), "el cierre no declara etapa"
    for entry in con_etapa:
        assert stage(entry.version_id).__name__ == entry.reversal
    for entry in [item for item in shadow.CORE_LINEAGE if not item.reversal]:
        with pytest.raises(LookupError):
            stage(entry.version_id)
    for malo in ("PHASE2_AMENDMENT_NOT_REGISTERED", "", NEWEST_NAME):
        with pytest.raises(LookupError):
            stage(malo)


# -- el vínculo con el linaje del candidato, y cómo falla cuando no cuadra --------------------------------------
def _miembro(version_id, reversal, record=None, parent=None):
    return types.SimpleNamespace(version_id=version_id, reversal=reversal, record=record, parent=parent,
                                 digest="0" * 64, head=None)


def _etapa_falsa(nombre, **cambios):
    """Un módulo de etapa sintético en `sys.modules`, con los tres vínculos que la resolución comprueba."""
    datos = {"OWN": (nombre.replace(".", "/") + ".py",), "PREDECESSOR": "PHASE2_ANCESTOR", "RECORD": None}
    datos.update(cambios)
    sys.modules[nombre] = types.SimpleNamespace(**datos)
    return nombre


def test_un_linaje_vacio_o_un_miembro_sin_etapa_fallan_con_su_propio_mensaje():
    with pytest.raises(StageResolutionError, match="lineage is empty"):
        _resolve([])
    with pytest.raises(StageResolutionError, match="declares no stage module"):
        _resolve([_miembro("PHASE2_CLOSURE", None)])


def test_una_etapa_que_no_se_nombra_entre_sus_fuentes_no_es_la_del_candidato():
    nombre = _etapa_falsa("fake_stage_without_itself", OWN=("clinical_core/otra_cosa.py",))
    try:
        with pytest.raises(StageResolutionError, match="does not name itself"):
            _resolve([_miembro("PHASE2_ANCESTOR", "fake_stage_ancestor"), _miembro("PHASE2_FAKE", nombre)])
        sin_own = _etapa_falsa("fake_stage_without_own", OWN=())
        with pytest.raises(StageResolutionError, match="declares no OWN"):
            _resolve([_miembro("PHASE2_FAKE", sin_own)])
    finally:
        sys.modules.pop(nombre, None)
        sys.modules.pop("fake_stage_without_own", None)


def test_una_etapa_que_nombra_a_otro_miembro_del_linaje_como_predecesor_falla_nombrando_los_dos():
    """Lo que esta comprobación detecta: que la etapa apunte a un miembro DISTINTO del que el linaje le pone
    delante. Un predecesor escrito en otra nomenclatura —`clinical_core.amendment_1` llama `P2X-1A` al cierre— no se
    puede comparar, y ese límite está declarado en la resolución en vez de obligar a reescribir módulos sellados."""
    nombre = _etapa_falsa("fake_stage_wrong_parent", PREDECESSOR="PHASE2_FAKE")
    try:
        with pytest.raises(StageResolutionError, match="does not occupy the position"):
            _resolve([_miembro("PHASE2_ANCESTOR", "fake_stage_ancestor"), _miembro("PHASE2_FAKE", nombre)])
        # y el caso real que lo obligó a ser así: la Enmienda 1 nombra `P2X-1A` y la resolución no se rompe
        import runtime_shadow as shadow
        assert stage("PHASE2_AMENDMENT_1").PREDECESSOR == "P2X-1A"
        assert shadow.CORE_LINEAGE[0].version_id == "PHASE2_CLOSURE"
    finally:
        sys.modules.pop(nombre, None)


def test_una_etapa_que_apunta_a_otro_registro_falla_nombrando_los_dos():
    nombre = _etapa_falsa("fake_stage_wrong_record", RECORD="docs/revision/OTRO.json")
    try:
        with pytest.raises(StageResolutionError, match="different records"):
            _resolve([_miembro("PHASE2_ANCESTOR", "fake_stage_ancestor"),
                      _miembro("PHASE2_FAKE", nombre, record="docs/revision/EL_SUYO.json")])
    finally:
        sys.modules.pop(nombre, None)


def test_el_vinculo_real_cuadra_en_los_tres_puntos_a_la_vez():
    """Lo que las cuatro pruebas de arriba comprueban al revés: el módulo de la etapa viva se nombra a sí mismo,
    ocupa la posición que el linaje le da y apunta al registro que el linaje le atribuye."""
    import runtime_shadow as shadow
    activo, modulo = _resolve()
    assert modulo is NEWEST
    assert NEWEST_NAME.replace(".", "/") + ".py" in NEWEST.OWN
    assert NEWEST.PREDECESSOR == shadow.CORE_LINEAGE[-2].version_id == activo.parent
    assert pathlib.Path(NEWEST.RECORD).name == pathlib.Path(activo.record).name


def declared_active_status() -> str:
    """Read the active record on disk, never a preview or the measured verdict."""
    import json
    record = json.loads((_repository_root() / ACTIVE.record).read_text(encoding="utf-8"))
    assert record["amendment"] == ACTIVE.version_id
    assert record["amended"]["core_digest"] == ACTIVE.digest
    status = record["certification"]["status"]
    assert status in (_shadow.CANDIDATE, _shadow.CERTIFIED), status
    return status


def replay_record_tests(record: str, commit: str, nodes: tuple[str, ...], *, preview: str | None = None) -> None:
    """Reproduce historical assertions on the exact source that sealed their record.

    Never change the live checkout or accept an old
    pass without actually running the named tests. The record's bytes and the
    source commit are independently pinned; a missing commit or any missing,
    skipped, failed or errored assertion is a hard failure.
    """
    import json
    import os
    import subprocess
    import sys
    import tempfile
    import xml.etree.ElementTree as ET
    root = _repository_root()
    historical_record = subprocess.check_output(
        ["git", "show", f"{commit}:{record}"], cwd=root)
    assert historical_record == (root / record).read_bytes(), record
    with tempfile.TemporaryDirectory(prefix="mrs-history-") as temporary:
        checkout = pathlib.Path(temporary) / "tree"
        xml = pathlib.Path(temporary) / "results.xml"
        subprocess.run(["git", "worktree", "add", "--quiet", "--detach", str(checkout), commit],
                       cwd=root, check=True, capture_output=True)
        try:
            assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=checkout,
                                           text=True).strip() == commit
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith(("MRS_", "PYTEST_")) and k != "PYTHONPATH"}
            if preview is not None:
                # Only the exact historical candidate may be viewed, in that
                # subprocess alone. No effect on the live status or gate.
                entry = json.loads((checkout / "docs/revision" / f"{preview}.json").read_text())
                assert entry["amendment"] == preview and entry["certification"]["status"] == "CANDIDATE"
                env["MRS_CORE_CERTIFICATION_PREVIEW"] = preview
            plugin = ["-p", "test_core_certification_preview"] if preview is not None else []
            result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                     *plugin, "--junitxml", str(xml), *nodes], cwd=checkout, env=env,
                                    capture_output=True, text=True, timeout=1200)
            assert result.returncode == 0, result.stdout + result.stderr
            cases = list(ET.parse(xml).iter("testcase"))
            observed = {case.attrib["classname"].replace(".", "/") + ".py::" + case.attrib["name"]
                        for case in cases}
            assert observed == set(nodes), (observed, nodes)
            assert len(cases) == len(nodes)
            assert all(not any(case.find(tag) is not None for tag in ("skipped", "failure", "error"))
                       for case in cases)
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(checkout)],
                           cwd=root, check=True, capture_output=True)
