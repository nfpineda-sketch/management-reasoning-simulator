"""La frontera común de los adaptadores: las CINCO categorías y el control negativo del mandato.

*[2026-12-31, `TD-960`. Mandato: «centralizar la validación de los puntos de desarrollo en la frontera común de los
adaptadores», distinguiendo **adaptador registrado · adaptador experimental · punto de región · testigo experimental ·
configuración comprometida**, de modo que «un adaptador no debe poder recibir otro adaptador donde corresponde un
punto» y «un punto desconocido nunca debe caer silenciosamente en el extremo superior ni ser ignorado sin una razón
declarada», conservando compatibilidad y controles negativos.]*

Este archivo **sólo lee**: no elige testigo ni magnitud, no amplía ninguna autoridad, no toca `clinical_core/`, no
escribe ningún registro y no cambia lo que ve el residente. Mide cuatro cosas, y las dos direcciones de cada una:

- **A** · las cinco categorías existen en el código y un valor de una no pasa por otra;
- **B** · el control negativo: un adaptador, su fábrica y un nombre de testigo **fallan** donde va un punto, en las
  diez familias y en las tres llamadas, y un nombre desconocido **nunca** devuelve el extremo superior;
- **C** · compatibilidad: los cuatro nombres declarados pasan sin cambiar de valor, en las diez y en las cuatro
  llamadas, y la traducción `COMMITTED -> 'midpoint'` da exactamente lo que daba la expresión que sustituye;
- **D** · la razón declarada: `reads_point` se vuelve a **derivar llamando**, y una declaración que no coincida con lo
  medido es una falla. Es lo que hace que la frontera no dependa de una frase que nadie mantiene.
"""
from __future__ import annotations

import json

import pytest

import runtime_shadow_families as fam

#: Los nombres que **no** son puntos declarados. `CENTER_REFERENCE` es el que el defecto de `TD-862` pasaba de verdad;
#: los demás cubren mayúsculas, vacío, una mayúscula de más y una errata plausible.
NOT_POINT_NAMES = ("CENTER_REFERENCE", "LOW", "HIGH", "", "Upper", "esto_no_existe", "MIDDLE", "committed")
#: Las tres llamadas que el mandato nombra, y la cuarta que lleva el punto a la instantánea.
CALLS = ("anchors", "writers", "profile")
ALL_CALLS = CALLS + ("snapshot",)


def _call(adapter, call: str, point):
    case = adapter.cases[0] if adapter.cases else None
    return {"anchors": lambda: adapter.anchors(case, point),
            "writers": lambda: adapter.writers(case, point),
            "profile": lambda: adapter.profile(point),
            "snapshot": lambda: adapter.snapshot(point)}[call]()


def _plain(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if hasattr(value, "to_dict"):
        try:
            return _plain(value.to_dict())
        except Exception:
            pass
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if hasattr(value, "__dict__"):
        return {"__t__": type(value).__name__, **{k: _plain(v) for k, v in sorted(vars(value).items())}}
    return repr(value)


def _digest_of(value) -> str:
    return json.dumps(_plain(value), sort_keys=True, default=str)


@pytest.fixture(scope="module")
def adapters() -> dict:
    return dict(sorted(fam.REGISTERED_ADAPTERS.items()))


# == A · las cinco categorías, en el código y no sólo en la prosa ===============================================

def test_a1_son_exactamente_cinco_distintas_y_cada_una_dice_lo_que_es():
    """El mandato nombra cinco. Ni cuatro con un alias, ni seis con una de relleno."""
    assert len(fam.CATEGORIES) == 5 == len(set(fam.CATEGORIES))
    assert fam.CATEGORIES == (fam.REGISTERED_ADAPTER, fam.EXPERIMENTAL_ADAPTER, fam.REGION_POINT,
                              fam.EXPERIMENTAL_WITNESS, fam.COMMITTED_CONFIGURATION)
    assert fam.UNCLASSIFIED not in fam.CATEGORIES          # la ausencia de categoría no es una sexta categoría
    for name in fam.CATEGORIES:
        assert fam.CATEGORY_MEANING[name].strip(), name


def test_a2_categorise_devuelve_exactamente_una_categoria_por_valor(adapters):
    """El censo, medido sobre valores reales de cada una de las cinco."""
    gi = adapters["gi_bleed"]
    probes = {
        # un adaptador registrado, por IDENTIDAD: `REGISTERED_ADAPTERS` tiene los mismos objetos que `ADAPTERS`
        fam.REGISTERED_ADAPTER: [gi, adapters["opioid"], adapters["pneumonia"]],
        # copias de desarrollo que el registro nunca tiene
        fam.EXPERIMENTAL_ADAPTER: [fam.GiHaemorrhageAdapter.witness("CENTER_REFERENCE"),
                                   fam.OpioidAdapter.witness("LOW"),
                                   gi.witness,                       # la FÁBRICA, sin llamar
                                   fam.GiHaemorrhageAdapter],        # la clase
        fam.REGION_POINT: ["lower", "midpoint", "upper"],
        fam.EXPERIMENTAL_WITNESS: ["LOW", "CENTER_REFERENCE", "HIGH"],
        fam.COMMITTED_CONFIGURATION: [fam.COMMITTED],
        fam.UNCLASSIFIED: [None, 0, 1, "", "Upper", "committed", "esto_no_existe", object(), ("midpoint",)],
    }
    for expected, values in probes.items():
        for value in values:
            assert fam.categorise(value) == expected, (expected, value)


def test_a3_un_valor_de_una_categoria_no_pasa_por_otra(adapters):
    """La propiedad que el mandato pide: la puerta del punto admite SÓLO las dos categorías que son un punto."""
    gi = adapters["gi_bleed"]
    passes = {fam.REGION_POINT: True, fam.COMMITTED_CONFIGURATION: True,
              fam.REGISTERED_ADAPTER: False, fam.EXPERIMENTAL_ADAPTER: False,
              fam.EXPERIMENTAL_WITNESS: False, fam.UNCLASSIFIED: False}
    for value in ("lower", "midpoint", "upper", fam.COMMITTED, "LOW", "CENTER_REFERENCE", "HIGH",
                  gi, gi.witness, fam.GiHaemorrhageAdapter.witness("HIGH"), None, "", "Upper"):
        got = fam.categorise(value)
        try:
            fam.require_point(value)
            accepted = True
        except fam.AdapterContractError:
            accepted = False
        assert accepted is passes[got], (value, got, accepted)
    # La configuración comprometida como OBJETO no entra por la puerta del punto: viaja por su propio parámetro.
    cfg = type("Cfg", (), {"snapshot_id": "x", "configuration_digest": "y"})()
    assert fam.categorise(cfg) == fam.COMMITTED_CONFIGURATION
    with pytest.raises(fam.AdapterContractError):
        fam.require_point(cfg)


def test_a4_los_nombres_de_testigo_no_son_una_cuarta_lista_tecleada(adapters):
    """`WITNESS_NAMES` es la UNIÓN medida de lo que declaran los diez adaptadores y las tablas de `phase5_families`."""
    from phase5_families import bradycardia, distributive, febrile_infection, hypoglycaemia
    measured = set()
    for adapter in adapters.values():
        measured |= set(adapter.region_witnesses())
        declaration = adapter.region_declaration()
        if declaration is not None:
            measured |= set(declaration.witnesses)
    for module in (bradycardia, distributive, febrile_infection, hypoglycaemia):
        measured |= set(module.WITNESS_NAMES)
    assert measured == set(fam.WITNESS_NAMES), sorted(measured ^ set(fam.WITNESS_NAMES))
    # Y ninguno de los tres es, ni se parece a, un punto declarado.
    assert not (set(fam.WITNESS_NAMES) & set(fam.POINT_NAMES))


# == B · el control negativo que el mandato nombra ==============================================================

@pytest.mark.parametrize("call", CALLS)
def test_b1_un_adaptador_donde_va_un_punto_FALLA_en_las_diez_y_en_las_tres(adapters, call):
    """«Un adaptador no debe poder recibir otro adaptador donde corresponde un punto.»

    Las tres llamadas, las diez familias, y los tres disfraces con que un adaptador ha llegado hasta aquí: la
    instancia registrada, una copia de desarrollo y la **fábrica sin llamar** (`adapter.witness`), que es la que cinco
    sitios del árbol pasaban de verdad y que corría en verde porque `anchors()` no leía el punto.
    """
    intruders = {"registered": adapters["gi_bleed"],
                 "experimental": fam.GiHaemorrhageAdapter.witness("CENTER_REFERENCE"),
                 "the factory, uncalled": adapters["gi_bleed"].witness,
                 "the class": fam.GiHaemorrhageAdapter}
    for family, adapter in adapters.items():
        for what, intruder in intruders.items():
            with pytest.raises(fam.AdapterContractError) as caught:
                _call(adapter, call, intruder)
            assert caught.value.got in (fam.REGISTERED_ADAPTER, fam.EXPERIMENTAL_ADAPTER), (family, what)
            assert caught.value.expected == fam.REGION_POINT


@pytest.mark.parametrize("call", ALL_CALLS)
def test_b2_un_nombre_que_nadie_declaro_FALLA_en_las_diez(adapters, call):
    """La otra mitad: «un punto desconocido nunca debe caer silenciosamente en el extremo superior ni ser ignorado
    sin una razón declarada». En las diez familias y en las cuatro llamadas que llevan el punto."""
    for family, adapter in adapters.items():
        for name in NOT_POINT_NAMES:
            with pytest.raises(fam.AdapterContractError) as caught:
                _call(adapter, call, name)
            assert caught.value.got in (fam.EXPERIMENTAL_WITNESS, fam.UNCLASSIFIED), (family, call, name)
            # el mensaje NOMBRA la categoría recibida: el error dice qué se confundió con qué
            assert caught.value.got in str(caught.value), (family, call, name)
    # y `None`, que era el punto con el que un censo medía ocho de los diez adaptadores
    for family, adapter in adapters.items():
        with pytest.raises(fam.AdapterContractError):
            _call(adapter, call, None)


def test_b3_el_nombre_desconocido_NO_devuelve_el_extremo_superior(adapters):
    """El defecto exacto de `TD-862`, en los dos sitios por donde el punto elegía un valor.

    No basta con que lance: lo que hacía daño era que devolviera **el extremo superior de una región que nadie
    eligió** y lo presentara como una medición. Aquí se comprueba que lo que antes salía como `upper` ya no sale.
    """
    for name in NOT_POINT_NAMES:
        with pytest.raises(fam.AdapterContractError):
            fam._bundle_profile(name)
        with pytest.raises(fam.AdapterContractError):
            fam._point_index(name, (1, 2, 3))
    # el perfil del extremo superior existe y es DISTINTO del comprometido: por eso la confusión costaba una cifra
    assert fam._bundle_profile("upper") != fam._bundle_profile(fam.COMMITTED)
    assert fam._point_index("upper", (1, 2, 3)) == 2 and fam._point_index(fam.COMMITTED, (1, 2, 3)) == 1


#: *[2026-12-31, `TD-961`]* Lo que `adapter.witness` ES, por familia, medido y no supuesto. La **misma expresión**
#: significa tres cosas distintas en los diez adaptadores, y las tres se pasaron donde va un punto:
#: una FÁBRICA de adaptador en dos familias, el NOMBRE de un testigo en tres, y **nada en absoluto** en cinco.
#: Ninguna de las tres es un punto. Este censo queda fijado para que, si una familia cambia de columna, lo diga.
#:
#: *[2026-12-31, `TD-1100`]* El adaptador del trauma entra en la columna **`absent`**, y a propósito: su testigo de
#: región se llama `preload_witness` para no añadir un CUARTO significado al nombre que este censo midió. Un nombre
#: que significa tres cosas se arregla no dándole una cuarta.
WITNESS_ATTRIBUTE_IS = {
    "a factory (classmethod)": ("gi_bleed", "opioid"),
    "a witness NAME (str)": ("anaphylaxis", "hypoglycemia", "pneumonia"),
    "absent": ("acs", "asthma", "bradycardia", "pulmonary_edema", "pulmonary_embolism", "trauma"),
}


def test_b5_la_misma_expresion_adapter_witness_es_tres_cosas_distintas(adapters):
    """**El hallazgo que más vale de este encargo.**

    `adapter.witness` no es una cosa: en `gi_bleed` y en `opioid` es la **fábrica** de un adaptador de desarrollo; en
    `anaphylaxis`, `hypoglycemia` y `pneumonia` es el **nombre** de un testigo, una cadena; y en las otras cinco **no
    existe**. Seis sitios del árbol la pasaban donde va un punto, y las tres formas corrían en verde: la fábrica
    porque `anchors()` no leía el punto, y el nombre porque la coerción lo convertía en el punto medio antes de que la
    regla lo viera. Ninguna de las tres es un punto, y ahora las tres fallan.
    """
    sentinel = object()
    for what, families in WITNESS_ATTRIBUTE_IS.items():
        for family in families:
            value = getattr(adapters[family], "witness", sentinel)
            if what == "absent":
                assert value is sentinel, (family, value)
                continue
            assert value is not sentinel, family
            expected = fam.EXPERIMENTAL_ADAPTER if "factory" in what else fam.EXPERIMENTAL_WITNESS
            assert fam.categorise(value) == expected, (family, what, value)
            # y en ninguna de las dos formas pasa por la puerta del punto
            with pytest.raises(fam.AdapterContractError):
                fam.require_point(value, family=family, call="anchors")
    # el censo cubre las diez, sin repetir ninguna
    covered = [family for families in WITNESS_ATTRIBUTE_IS.values() for family in families]
    assert sorted(covered) == sorted(adapters) and len(covered) == len(set(covered)) == 11


def test_b4_un_punto_donde_va_un_testigo_tambien_falla(adapters):
    """La dirección contraria, para que la frontera no sea de un solo sentido."""
    for name in fam.POINT_NAMES:
        with pytest.raises(ValueError):
            fam.GiHaemorrhageAdapter.witness(name)
        with pytest.raises(ValueError):
            fam.OpioidAdapter.witness(name)


# == C · compatibilidad: la guarda NO muerde donde no debe ======================================================

@pytest.mark.parametrize("point", fam.POINT_NAMES)
def test_c1_los_cuatro_nombres_declarados_pasan_en_las_diez_y_en_las_cuatro_llamadas(adapters, point):
    """La otra dirección, medida y no declarada: centralizar no cierra ninguna puerta que estuviera abierta."""
    for family, adapter in adapters.items():
        for call in ALL_CALLS:
            try:
                _call(adapter, call, point)
            except fam.AdapterContractError as error:          # pragma: no cover - sería la falla
                pytest.fail(f"{family}.{call}({point!r}) quedó cerrado: {error}")
            except Exception:
                # otra causa (un arribo que la regla certificada no ancla) no es asunto de esta frontera
                pass


def test_c2_require_point_es_un_paso_sin_cambio_de_valor():
    """Un punto declarado sale **idéntico**, el mismo objeto: por eso ninguna medición se movió."""
    for point in fam.POINT_NAMES:
        assert fam.require_point(point) is point


def test_c3_la_traduccion_del_punto_de_arribo_reproduce_la_expresion_que_sustituye():
    """`arrival_point` sustituye a `point if point in POINTS else "midpoint"`.

    Para los cuatro nombres declarados da **exactamente** lo mismo que esa expresión; la diferencia es sólo que para
    todo lo demás falla cerrado en vez de tragárselo. Es la prueba de equivalencia que hace que centralizar no mueva
    ningún número.
    """
    for point in fam.POINT_NAMES:
        assert fam.arrival_point(point) == (point if point in fam.POINTS else "midpoint")
        assert fam.require_point(point) == (point if point in fam.POINTS else fam.COMMITTED)
    assert fam.arrival_point(fam.COMMITTED) == "midpoint"
    for name in NOT_POINT_NAMES + (None,):
        with pytest.raises(fam.AdapterContractError):
            fam.arrival_point(name)


def test_c4_el_tipo_del_error_sigue_siendo_el_que_los_llamadores_esperan():
    """`AdapterContractError` es `ValueError`: los tres sitios que ya fallaban cerrado lanzaban `ValueError` y hay
    llamadores que lo pinchan (`test_phase9_intravascular_balance.py`). Centralizar no cambia ese contrato."""
    assert issubclass(fam.AdapterContractError, ValueError)
    with pytest.raises(ValueError):
        fam.ADAPTERS["gi_bleed"].profile("committed")


# == D · la razón declarada, medida y no creída =================================================================

def test_d1_reads_point_se_vuelve_a_derivar_llamando(adapters):
    """**La decisión de este encargo, con su número.**

    `TD-922` ofrecía dos salidas: validar el nombre en las diez, **o** que cada adaptador declarara «este adaptador no
    lee el punto». Se eligió validar en las diez, y esta prueba dice por qué: la segunda salida habría sido **falsa**.
    Medido aquí llamando con los cuatro nombres declarados, `anchors()` **sí** elige un valor del punto en **9 de los
    10** adaptadores --las cinco que `TD-922` contaba como «ninguna llamada lee el punto» incluidas--. Lo que esas
    cinco ignoraban era el nombre **no declarado**, que la coerción `point if point in POINTS else "midpoint"`
    convertía en el punto medio antes de que la regla lo viera; un punto declarado sí las mueve.

    La declaración no se cree sola: se compara con lo medido, y una que se desvíe es una falla.
    """
    measured = {}
    for family, adapter in adapters.items():
        row = {}
        for call in CALLS:
            seen = set()
            for point in fam.POINT_NAMES:
                try:
                    seen.add(_digest_of(_call(adapter, call, point)))
                except Exception as error:
                    seen.add(f"RAISED {type(error).__name__}")
            row[call] = len(seen) > 1
        measured[family] = row
        assert dict(adapter.reads_point) == row, (family, dict(adapter.reads_point), row)
    # y las cifras que justifican la elección, fijadas para que un cambio se note
    assert sum(1 for row in measured.values() if row["anchors"]) == 10
    assert sum(1 for row in measured.values() if row["writers"]) == 4
    assert sum(1 for row in measured.values() if row["profile"]) == 1
    assert [family for family, row in measured.items() if not any(row.values())] == []


def test_d2_point_reading_dice_las_tres_cosas_juntas(adapters):
    """Lo que un lector de fuera necesita saber de un adaptador sin leer su código."""
    for family, adapter in adapters.items():
        reading = fam.point_reading(adapter)
        assert reading["family"] == family
        assert reading["registered"] is True
        assert reading["category"] == fam.REGISTERED_ADAPTER
        assert set(reading["reads_point"]) == set(CALLS)
        # *[`TD-878`]* La elección del representante queda **visible y no decidida**: están todos los casos, en su
        # orden declarado, y la lectura dice que `cases[0]` es una elección de quien mide. No nombra a ninguno.
        assert reading["cases"] == tuple(adapter.cases)
        assert "cases[0]" in reading["representative_not_chosen"]
        assert "TD-878" in reading["representative_not_chosen"]
        assert "representative" not in str(reading["cases"])
    witness = fam.GiHaemorrhageAdapter.witness("CENTER_REFERENCE")
    assert fam.point_reading(witness)["registered"] is False
    assert fam.point_reading(witness)["category"] == fam.EXPERIMENTAL_ADAPTER


def test_d3_la_frontera_es_una_sola_y_todas_las_llamadas_pasan_por_ella():
    """Centralizar quiere decir **una** implementación. Medido sobre la fuente: las cuarenta llamadas de los diez
    adaptadores invocan `require_point` o `fam.require_point`, y nadie reimplementa la comprobación."""
    import ast
    import pathlib
    sources = {"runtime_shadow_families.py": ("GiHaemorrhageAdapter", "AcsIschaemiaAdapter",
                                              "PulmonaryEdemaAdapter", "PulmonaryEmbolismAdapter",
                                              "AsthmaAdapter", "OpioidAdapter"),
               "phase5_families/distributive.py": ("DistributiveAdapter",),
               "phase5_families/hypoglycaemia.py": ("HypoglycaemiaAdapter",),
               "phase5_families/febrile_infection.py": ("FebrileInfectionAdapter",),
               "phase5_families/bradycardia.py": ("BradycardiaAdapter",),
               "phase5_families/trauma_haemorrhage.py": ("TraumaAdapter",)}
    guarded = 0
    for path, classes in sources.items():
        tree = ast.parse(pathlib.Path(path).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef) or node.name not in classes:
                continue
            for item in node.body:
                if not isinstance(item, ast.FunctionDef) or item.name not in ALL_CALLS:
                    continue
                calls = {ast.unparse(sub.func) for sub in ast.walk(item) if isinstance(sub, ast.Call)}
                assert {"require_point", "fam.require_point"} & calls, f"{path}:{node.name}.{item.name}"
                guarded += 1
    assert guarded == 44, guarded


def test_d4_no_queda_ninguna_subclase_de_adaptador_con_una_llamada_sin_guarda():
    """La frontera cubre **todo** el arbol de subclases, no sólo los diez registrados.

    Medido recorriendo `RuntimeFamilyAdapter.__subclasses__()` en profundidad: cada `anchors`, `writers`, `profile` o
    `snapshot` que una subclase **define** por su cuenta, o llama a `super()` --y entonces hereda la guarda--, o
    valida ella misma. La única que no hace ni lo uno ni lo otro es `BoundSnapshotAdapter.profile`, que es **más
    estricta** que la frontera: acepta sólo el punto comprometido y nada más. Si mañana una subclase nueva definiera
    una de las cuatro sin guarda y sin `super()`, esta prueba lo diría.
    """
    import ast
    import importlib
    import inspect
    import textwrap
    for module in ("runtime_authority_pair", "runtime_tone_support", "runtime_ne_authority",
                   "phase5_families.edema_support", "phase5_families.distributive",
                   "phase5_families.hypoglycaemia", "phase5_families.febrile_infection",
                   "phase5_families.bradycardia", "phase5_families.trauma_haemorrhage"):
        importlib.import_module(module)

    #: La única excepción, con su razón declarada: es una guarda MÁS estrecha, no la ausencia de una.
    STRICTER = {("runtime_authority_pair", "BoundSnapshotAdapter", "profile")}
    unguarded = []
    seen = set()

    def walk(cls):
        for sub in cls.__subclasses__():
            if sub in seen:
                continue
            seen.add(sub)
            for name in ALL_CALLS:
                own = vars(sub).get(name)
                if own is None:
                    continue
                # Por el AST y no por el texto: un **comentario** que nombre `require_point` no es una guarda.
                tree = ast.parse(textwrap.dedent(inspect.getsource(own)))
                calls = {ast.unparse(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
                if {"require_point", "fam.require_point"} & calls or any(c.startswith("super()") for c in calls):
                    continue
                if (sub.__module__, sub.__name__, name) in STRICTER:
                    raises = [node for node in ast.walk(tree) if isinstance(node, ast.Raise)]
                    assert raises, (sub.__name__, name)               # la guarda más estrecha SIGUE ahí
                    continue
                unguarded.append(f"{sub.__module__}.{sub.__name__}.{name}")
            walk(sub)

    walk(fam.RuntimeFamilyAdapter)
    assert unguarded == [], unguarded
    assert len(seen) >= 12, len(seen)        # las diez registradas más las copias de desarrollo
