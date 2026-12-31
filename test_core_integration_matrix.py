"""El consumidor real de la matriz única de integración: ejecuta sus mecanismos y fija lo que miden.

*[2026-12-31, `TD-1401`]* **Por qué existe.** `TD-869` dejó una regla del mandato escrita en palabras: «no mantengas
código de análisis que aparenta aportar evidencia pero nunca se ejecuta». `TD-921` la aplicó a un módulo. Esta capa
cierra el **residuo** medido de esa regla: de los 109 módulos `*_analysis.py` de la raíz, uno seguía sin ninguna
prueba y sin ningún consumidor —`test_core_integration_matrix_analysis.py`—, y no es uno cualquiera: el Decision File
lo cita como «la matriz única de integración» del punto 5 del mandato del 2026-12-29, cuya cifra de cabecera es
**cuántos pacientes corren de verdad sobre el núcleo común**. Es decir: la medición con la que el proyecto dice
priorizar su desarrollo no la ejecutaba nadie, nada fijaba sus cifras y nada habría dicho que se movieran.

**Qué fija y qué no.** Fija **propiedades sobre todos los sitios**, que es la lección de `TD-920`: una prueba que
clava una cifra envejece con el árbol; una que clava una identidad, no. La única cifra absoluta es un **piso** de
pacientes que corren, y un piso sólo se puede mover hacia arriba: si una línea paralela migra una familia más, la
cifra sube y esta capa sigue verde; si algo se rompe, baja y esta capa lo dice.

Esta capa **sólo lee y ejecuta**: no escribe ningún parámetro, no elige ningún testigo, no toca `clinical_core/` y no
amplía ninguna autoridad.
"""
from __future__ import annotations

import inspect

import pytest

import test_core_integration_matrix_analysis as M

#: Los mecanismos del módulo, declarados aquí para que una prueba compruebe que **todos** se ejecutan. Si mañana se
#: añade uno y no se ejercita, `test_d1` lo dice: es exactamente lo que faltaba cuando el módulo no tenía consumidor.
MECANISMOS = (
    "bank", "declared_cases", "course_outcomes", "patients_on_the_core", "families_without_an_adapter",
    "cases_the_adapter_leaves_out", "why_cases_do_not_run", "interventions_per_family", "certification_per_family",
    "authority_per_family", "_runtime_authority_flag", "the_matrix", "priorities", "matrix_problems",
    "what_this_matrix_does_not_say",
)

#: *[2026-12-31]* El piso medido hoy. Un piso, no una igualdad: la dirección en la que esta cifra puede moverse sin
#: que nada esté roto es **hacia arriba**, y una familia migrada por otra línea la sube.
PISO_DE_PACIENTES_QUE_CORREN = 25


@pytest.fixture(scope="module")
def cabecera() -> dict:
    return M.patients_on_the_core()


@pytest.fixture(scope="module")
def matriz() -> dict:
    return M.the_matrix()


# -- A. la matriz se sostiene sobre lo ejecutado ----------------------------------------------------------------------
def test_a1_la_matriz_no_tiene_problemas():
    assert M.matrix_problems() == [], M.matrix_problems()


def test_a2_las_tres_categorias_PARTEN_el_banco_sin_hueco_ni_solape(cabecera):
    """La identidad, que es lo que no envejece: cada caso del banco cae en exactamente una categoría."""
    total = cabecera["cases_in_the_bank"]
    assert cabecera["run_on_the_core"] + cabecera["declared_but_fail"] + cabecera["no_adapter"] == total
    assert len(cabecera["by_case"]) == total
    casos_del_banco = tuple(c for casos in M.bank().values() for c in casos)
    assert sorted(cabecera["by_case"]) == sorted(casos_del_banco), "un caso del banco quedó fuera, o sobra uno"
    assert len(set(casos_del_banco)) == total, "el banco repite un identificador de caso"
    assert cabecera["families_in_the_bank"] == len(M.bank())


def test_a3_la_proporcion_es_el_cociente_y_no_un_numero_aparte(cabecera):
    assert cabecera["share_on_the_core"] == cabecera["run_on_the_core"] / cabecera["cases_in_the_bank"]


def test_a4_el_piso_de_pacientes_que_corren(cabecera):
    """La única cifra absoluta de esta capa, y sólo puede moverse hacia arriba. Si sube, se sube el piso y se dice
    la cifra nueva; si baja, algo que corría dejó de correr."""
    assert cabecera["run_on_the_core"] >= PISO_DE_PACIENTES_QUE_CORREN, cabecera
    assert cabecera["cases_in_the_bank"] >= 31 and cabecera["families_in_the_bank"] >= 12


def test_a5_correr_en_sombra_NO_es_tener_autoridad(matriz):
    """La fila que impide que la matriz diga que diez familias «funcionan sobre el núcleo»."""
    assert matriz["authority"]["runtime_authority_flag"] is False
    assert M._runtime_authority_flag() is False, "la bandera se lee del módulo de sombra, no se afirma aquí"
    con_autoridad = matriz["authority"]["families_with_live_authority"]
    corren = tuple(f for f, fila in matriz["by_family"].items() if fila["run_on_the_core"])
    assert set(con_autoridad) < set(corren), (con_autoridad, corren)
    assert len(con_autoridad) == 1 and con_autoridad[0] == "gi_bleed", con_autoridad


def test_a6_la_fila_de_autoridad_NOMBRA_la_concesion_viva_y_su_dominio():
    """*[2026-12-31, `TD-1402`]* La fila leía la concesión con `getattr` siendo un **mapeo**: decía `grant: None` y
    **ninguna** familia con autoridad viva, con la autoridad de presión de GI viva sobre sus dos casos. Dormía porque
    nadie ejecutaba el módulo. Esta prueba exige que la fila nombre la concesión y su dominio, no que no reviente."""
    import runtime_pressure_grant as concesiones

    fila = M.authority_per_family()
    assert fila["grant"] == concesiones.LIVE_GRANT_ID, fila["grant"]
    assert fila["grant"], "una concesión sin nombre es la lectura rota de antes"
    gi = fila["by_family"]["gi_bleed"]
    assert gi["live_authority"] is True
    assert gi["cases"] == tuple(sorted(dict(concesiones.LIVE_GRANT)["cases"])), gi
    assert gi["variables"] == tuple(sorted(dict(concesiones.LIVE_GRANT)["domain"])) == ("dbp", "map", "sbp"), gi
    # Y ninguna otra familia la tiene: el dominio de la concesión es de un solo adaptador.
    otras = [f for f, row in fila["by_family"].items() if row["live_authority"] and f != "gi_bleed"]
    assert otras == [], otras


def test_a7_control_una_concesion_sin_los_nombres_que_el_arbol_usa_NO_pasa(monkeypatch):
    """La otra dirección. Si la concesión dejara de traer `cases` o `domain` —o si alguien volviera a leerla por
    atributos— la fila saldría vacía, y eso es lo que esta prueba rechaza."""
    import runtime_pressure_grant as concesiones

    monkeypatch.setattr(concesiones, "LIVE_GRANT", {"grant_id": "X", "variables": ("sbp",), "familia": ()})
    fila = M.authority_per_family()
    assert fila["by_family"]["gi_bleed"]["live_authority"] is False, "el control no llegó a vaciar la fila"
    with pytest.raises(AssertionError):
        assert fila["grant"] == concesiones.LIVE_GRANT_ID


# -- B. las prioridades explican lo pendiente --------------------------------------------------------------------------
def test_b1_cada_prioridad_nombra_casos_que_de_verdad_no_corren(cabecera):
    corriendo = {c for c, fila in cabecera["by_case"].items() if fila["status"] == M.RUNS}
    for fila in M.priorities():
        assert fila["patients_gained"] == len(fila["cases"]), fila
        assert fila["cases"], fila
        assert not (set(fila["cases"]) & corriendo), fila


def test_b2_estan_ordenadas_por_pacientes_ganados():
    ganados = [fila["patients_gained"] for fila in M.priorities()]
    assert ganados == sorted(ganados, reverse=True), ganados


def test_b3_las_prioridades_explican_todo_lo_pendiente(cabecera):
    pendientes = cabecera["declared_but_fail"] + cabecera["no_adapter"]
    assert sum(fila["patients_gained"] for fila in M.priorities()) >= pendientes


def test_b4_una_familia_sin_adaptador_no_tiene_ningun_caso_corriendo(cabecera):
    for familia in M.families_without_an_adapter():
        estados = {cabecera["by_case"][c]["status"] for c in M.bank()[familia]}
        assert estados == {M.NO_ADAPTER}, (familia, estados)
    assert set(M.families_without_an_adapter()) <= set(M.bank())


def test_b5_un_caso_que_el_adaptador_deja_fuera_esta_en_el_banco_y_no_declarado():
    declarados = M.declared_cases()
    for familia, entrada in M.cases_the_adapter_leaves_out().items():
        assert set(entrada["missing"]) <= set(M.bank()[familia])
        assert not (set(entrada["missing"]) & set(declarados[familia]))


def test_b6_ningun_adaptador_declara_un_caso_que_el_banco_no_tiene():
    del_banco = {c for casos in M.bank().values() for c in casos}
    for familia, casos in M.declared_cases().items():
        assert set(casos) <= del_banco, (familia, sorted(set(casos) - del_banco))


# -- C. los controles: romper a propósito lo que estas guardas protegen --------------------------------------------------
def test_c1_control_una_particion_que_no_suma_se_detecta(monkeypatch):
    falsa = dict(M.patients_on_the_core())
    falsa["run_on_the_core"] = falsa["run_on_the_core"] + 1
    monkeypatch.setattr(M, "patients_on_the_core", lambda: falsa)
    assert any("no suman el banco" in p for p in M.matrix_problems()), M.matrix_problems()


def test_c2_control_un_adaptador_que_declara_un_caso_inventado_se_detecta(monkeypatch):
    monkeypatch.setattr(M, "declared_cases", lambda: {"gi_bleed": ("un_caso_que_no_existe",)})
    assert any("no están en el banco" in p for p in M.matrix_problems()), M.matrix_problems()


def test_c3_control_la_bandera_de_autoridad_encendida_se_detecta(monkeypatch):
    monkeypatch.setattr(M, "_runtime_authority_flag", lambda: True)
    assert any("COMMON_CORE_RUNTIME_AUTHORITY" in p for p in M.matrix_problems()), M.matrix_problems()


def test_c4_control_prioridades_que_no_explican_lo_pendiente_se_detectan(monkeypatch):
    monkeypatch.setattr(M, "priorities", lambda: ())
    problemas = M.matrix_problems()
    assert any("sin explicar" in p for p in problemas), problemas


def test_c5_control_el_curso_se_EJECUTA_y_un_fallo_se_clasifica_en_vez_de_tragarse():
    """Que la matriz cuente «corre» significa que el curso llegó al final, y un caso declarado que revienta sale
    clasificado con su excepción. Las dos caras están en el árbol real: hay al menos un caso de cada."""
    estados = {estado for _c, _f, estado, _d in M.course_outcomes()}
    assert estados == {M.RUNS, M.DECLARED_BUT_FAILS}, estados
    fallos = [(c, d) for c, _f, estado, d in M.course_outcomes() if estado == M.DECLARED_BUT_FAILS]
    assert fallos and all(detalle for _c, detalle in fallos), fallos
    assert M.why_cases_do_not_run(), "si no hubiera razones, la fila de prioridades sería decorativa"


# -- D. lo que esta capa garantiza del módulo ------------------------------------------------------------------------
def test_d1_este_arnes_ejecuta_TODOS_los_mecanismos_del_modulo():
    """La prueba que faltaba cuando el módulo no tenía consumidor: si mañana se añade un mecanismo y no se
    ejercita, esto lo dice en vez de que el mecanismo duerma."""
    # `course_outcomes` va envuelta en `functools.lru_cache`, así que no es una función para `inspect`: se desenvuelve
    # por `__wrapped__`. Sin eso el censo de mecanismos dejaría fuera justo la que EJECUTA los cursos.
    del_modulo = {n for n, o in vars(M).items()
                  if getattr(getattr(o, "__wrapped__", o), "__module__", None) == M.__name__
                  and inspect.isfunction(getattr(o, "__wrapped__", o))}
    assert del_modulo == set(MECANISMOS), sorted(del_modulo ^ set(MECANISMOS))
    fuente = __import__("pathlib").Path(__file__).read_text(encoding="utf-8")
    for mecanismo in MECANISMOS:
        assert f"M.{mecanismo}(" in fuente, mecanismo


def test_d2_el_modulo_sigue_siendo_de_solo_lectura():
    ruta = __import__("pathlib").Path(M.__file__)
    fuente = ruta.read_text(encoding="utf-8")
    for prohibido in ("write_text", "mkdir(", "unlink(", "anthropic", "openai", "requests", "subprocess"):
        assert prohibido not in fuente, prohibido


def test_d3_lo_que_la_matriz_NO_dice_se_devuelve_y_no_se_calla():
    dice_que_no = M.what_this_matrix_does_not_say()
    assert len(dice_que_no) >= 6 and all(isinstance(t, str) and t for t in dice_que_no)
    assert any("validado clínicamente" in t for t in dice_que_no)
    assert any("sombra" in t and "autoridad" in t for t in dice_que_no)


def test_d4_las_filas_por_familia_cubren_el_banco_entero(matriz):
    assert set(matriz["by_family"]) == set(M.bank())
    for familia, fila in matriz["by_family"].items():
        assert fila["cases_in_the_bank"] == len(M.bank()[familia])
        assert fila["run_on_the_core"] <= fila["cases_in_the_bank"]
        assert fila["declared_by_the_adapter"] <= fila["cases_in_the_bank"]
        assert fila["certification"] in ("CERTIFIED", "REGISTERED_ONLY", "NO_ADAPTER")
    assert M.interventions_per_family() and M.certification_per_family() and M.authority_per_family()


# -- E. la regla general de `TD-869`, no sólo este módulo --------------------------------------------------------------
#: Módulos `*_analysis.py` a los que se les permite no tener consumidor. **Vacío a propósito.** Está aquí para que
#: añadir uno sea una decisión escrita y no un silencio: si una línea nueva necesita un módulo de análisis sin
#: consumidor, escribe su nombre y su razón, y entonces la excepción se ve.
SIN_CONSUMIDOR_DECLARADOS: dict = {}


def _modulos_de_analisis_sin_consumidor(raiz=None) -> dict:
    """Censo estático: qué módulo `*_analysis.py` de `raiz` no tiene ni pruebas propias ni quien lo importe.

    **Estático a propósito.** Un barrido que llamara a toda función pública de cada módulo alcanzaría un `write_*` y
    reescribiría un documento generado sin que nadie lo pida; ya le pasó a otra línea esta misma noche. Aquí sólo se
    lee el texto de los archivos y se busca el nombre del módulo: ninguna función ajena se ejecuta.

    `raiz` existe para que el control de `test_e2` pueda medir un árbol de juguete sin parchear `pathlib`.
    """
    import pathlib
    import re

    import test_tree_sources as ts

    raiz = pathlib.Path(__file__).resolve().parent if raiz is None else pathlib.Path(raiz)
    modulos = sorted(p.name for p in raiz.glob("*_analysis.py"))
    # El censo pasa por el enumerador ÚNICO del árbol (`TD-840`, `TD-1651`) y no por un `rglob` crudo con su propio
    # filtro. La lección que ese filtro guardaba sigue en pie y está ahí: se excluye el DIRECTORIO `.claude/` por la
    # ruta RELATIVA, porque el propio árbol de trabajo puede vivir dentro de un `.claude/worktrees/...` y filtrar por
    # la absoluta dejaría el censo en **cero** archivos sin decirlo. Al centralizarla, `test_tree_sources.test_a4`
    # puede comprobar que nadie vuelve a escribirla a mano, y `test_e3` sigue midiendo que no devuelve la lista vacía.
    fuentes = {p: p.read_text(encoding="utf-8", errors="replace") for p in ts.python_files(raiz)}
    # Un solo barrido: de cada archivo se sacan los nombres de módulo de análisis que menciona. Comparar 109 troncos
    # contra 370 archivos uno a uno cuesta 40 000 búsquedas y noventa segundos; esto cuesta una pasada.
    NOMBRE = re.compile(r"\b(\w+_analysis)\b")
    mencionados = set()
    for ruta, texto in fuentes.items():
        propios = {m for m in NOMBRE.findall(texto)} - {ruta.stem}
        mencionados |= propios
    huerfanos = {}
    for nombre in modulos:
        tronco = nombre[:-3]
        if tronco in mencionados:
            continue
        if re.search(r"^def test_", fuentes[raiz / nombre], re.M):
            continue
        huerfanos[nombre] = {"consumidores": 0, "pruebas_propias": 0}
    return huerfanos


def test_e1_ningun_modulo_de_analisis_se_queda_sin_quien_lo_ejecute():
    """La regla del mandato en `TD-869`, aplicada al árbol entero y no a un caso: «no mantengas código de análisis que
    aparenta aportar evidencia pero nunca se ejecuta».

    El residuo que cerró esta rama era **uno** de 109: la matriz del punto 5, con 15 mecanismos, 0 pruebas y 0
    consumidores, citada por el Decision File como la medición con la que se prioriza el desarrollo. Nada fijaba sus
    cifras, y la fila de autoridad llevaba una lectura rota (`TD-1402`) que nadie podía ver.
    """
    huerfanos = {n: d for n, d in _modulos_de_analisis_sin_consumidor().items()
                 if n not in SIN_CONSUMIDOR_DECLARADOS}
    assert huerfanos == {}, (
        "estos módulos de análisis no los ejecuta nadie: dales un consumidor que ejercite sus mecanismos, o "
        f"decláralos en SIN_CONSUMIDOR_DECLARADOS con su razón -> {sorted(huerfanos)}")


def test_e2_control_un_modulo_sin_consumidor_SI_se_detecta(tmp_path):
    """La otra dirección: sin este control, `test_e1` pasaría igual si el censo dejara de ver los módulos.

    Tres casos en un árbol de juguete: el huérfano sale; el que alguien importa, no; y el que tiene pruebas propias,
    tampoco.
    """
    (tmp_path / "test_huerfano_analysis.py").write_text("def medir():\n    return 1\n", encoding="utf-8")
    (tmp_path / "test_importado_analysis.py").write_text("def medir():\n    return 2\n", encoding="utf-8")
    (tmp_path / "test_con_pruebas_analysis.py").write_text(
        "def medir():\n    return 3\n\n\ndef test_a1():\n    assert medir() == 3\n", encoding="utf-8")
    (tmp_path / "consumidor.py").write_text("import test_importado_analysis\n", encoding="utf-8")
    assert set(_modulos_de_analisis_sin_consumidor(tmp_path)) == {"test_huerfano_analysis.py"}, \
        _modulos_de_analisis_sin_consumidor(tmp_path)


def test_e3_el_censo_ve_el_arbol_y_no_devuelve_una_lista_vacia():
    """Un censo que devolviera la lista vacía haría pasar a `test_e1` sin medir nada. Es el defecto que esta misma
    rama encontró en su propia primera versión —filtrar `.claude` sobre la ruta ABSOLUTA deja el censo en cero dentro
    de un árbol de trabajo— y por eso se comprueba."""
    import pathlib

    import test_tree_sources as ts

    raiz = pathlib.Path(__file__).resolve().parent
    assert len(sorted(raiz.glob("*_analysis.py"))) >= 100
    fuentes = ts.python_files(raiz)
    assert len(fuentes) >= 300, len(fuentes)
