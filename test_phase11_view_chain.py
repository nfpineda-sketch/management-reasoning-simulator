"""Qué garantiza la reparación de la puerta del listado de la vista histórica (`TD-762`, `FD-VIEW-01`).

**Sólo lectura.** Mide, sobre la vista histórica compuesta, que las **tres** puertas por las que un lector puede
llegar a una fuente del núcleo —el texto, los bytes y el listado— responden **lo mismo**, y que ese «lo mismo» es lo
que el registro del cierre tiene sellado. Es la propiedad que la reparación añade; las pruebas de reversión viven en
`test_phase2_amendment_7_lineage.py` y las de los digestos de congelamiento en `test_phase2_amendment_lineage.py`, y
aquí **no se repiten**.

Los controles de este arnés van en las dos direcciones: un control **positivo** que comprueba que la medición
distingue (un byte distinto en una sola fuente cambia el digesto) y uno **negativo** que comprueba que la decisión de
las puertas no se tragó nada (los archivos propios de la etapa y los que no son fuentes del núcleo siguen fuera).

Registro: `docs/PHASE11_VIEW_CHAIN.md`. Residuo declarado: `TD-810`.
"""

import hashlib
import json
import pathlib

import pytest

import reader_succession as succession
from clinical_core import amendment_1 as a1
from clinical_core import amendment_7 as a7
from clinical_core import blood_fluid_calibration as bf
from test_core_stage import NEWEST as newest

RAIZ = pathlib.Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def bajo_la_vista():
    """El mapa `archivo -> sha256` que un lector obtiene **recorriendo** el paquete dentro de la vista del cierre."""
    with newest.closure_view(), succession.historical_reader_view():
        yield bf.freeze_sources()


@pytest.fixture(scope="module")
def sellado():
    return json.loads(a1.CLOSURE_RECORD.read_text(encoding="utf-8"))


# -- 1 · las tres puertas responden lo mismo, y es lo sellado ---------------------------------------------------------

def test_a1_el_recorrido_devuelve_rutas_de_verdad_y_su_texto_es_el_suyo(bajo_la_vista):
    """Lo que el listado entrega **es** una ruta: `str()` es su ruta real, no el repr de un envoltorio.

    Ésta es la mitad que la primera versión de la reparación no tenía, y la medición la halló: con las dos puertas
    compuestas un lector recibe un envoltorio para **cada** fuente, y un envoltorio sin `__str__` rompe `sorted()`,
    `relative_to` y `Path(p)` en los lectores del propio núcleo.
    """
    with newest.closure_view(), succession.historical_reader_view():
        items = sorted((bf.ROOT / "clinical_core").rglob("*.py"))
        assert items, "la vista no devolvió ninguna fuente: no habría nada que medir"
        for item in items:
            assert isinstance(item, pathlib.PurePath), f"{item!r} no es una ruta"
            assert str(item) == item.__fspath__() == str(RAIZ / item.relative_to(bf.ROOT).as_posix())


def test_a2_la_puerta_del_listado_y_la_de_la_division_dan_el_mismo_archivo(bajo_la_vista):
    """`rglob` y `/` tienen que coincidir: eran justo las dos que respondían distinto."""
    with newest.closure_view(), succession.historical_reader_view():
        for relative, digest in bajo_la_vista.items():
            por_division = bf.ROOT / relative
            assert hashlib.sha256(por_division.read_bytes()).hexdigest() == digest, relative


def test_a3_y_las_tres_coinciden_con_lo_que_el_registro_del_cierre_tiene_sellado(bajo_la_vista, sellado):
    """La propiedad entera, en una línea: el recorrido, la división y el texto dan el **mismo** archivo, y es el del
    cierre. Antes de la reparación, 15 de estas fuentes daban sus bytes VIVOS."""
    fuentes = sellado["sources"]
    comunes = [r for r in bajo_la_vista if r in fuentes]
    assert len(comunes) >= 90, f"el recorrido sólo cubrió {len(comunes)} fuentes del registro"
    with newest.closure_view(), succession.historical_reader_view():
        for relative in comunes:
            por_texto = hashlib.sha256(a1.p2x1a_text(relative).encode("utf-8")).hexdigest()
            assert bajo_la_vista[relative] == fuentes[relative] == por_texto, relative


# -- 2 · control positivo: la medición distingue ----------------------------------------------------------------------

def test_b1_control_positivo_un_byte_distinto_en_una_sola_fuente_cambia_el_digesto(bajo_la_vista):
    """Si esto no mordiera, los tres asertos de arriba no probarían nada."""
    import test_phase11_cert_triage_analysis as triaje

    control = triaje.control_del_mapa_de_fuentes()
    assert control["antes"] == control["sellado"], "la vista sola ya debería dar el digesto sellado"
    assert control["control_negativo_un_archivo"] != control["sellado"]
    assert control["control_negativo_ceros"] != control["sellado"]
    assert control["control_negativo_un_archivo"] != control["control_negativo_ceros"]


# -- 3 · control negativo: la decisión de las puertas no se tragó nada -------------------------------------------------

def test_c1_los_archivos_propios_de_la_etapa_siguen_fuera_del_arbol_anterior(bajo_la_vista):
    """`_of_this_tree` **excluye** lo propio de la etapa: un árbol anterior no contiene el módulo de esta etapa."""
    for propio in a7.OWN:
        assert propio not in bajo_la_vista, f"{propio} no debería estar en el árbol del cierre"


def test_c2_la_decision_de_las_puertas_dice_que_no_a_lo_que_no_es_una_fuente_del_nucleo():
    """Y dice que no a lo que no es una fuente del núcleo: ni `None`, ni un documento, ni algo fuera del paquete."""
    puerta = a7._A6Dir(RAIZ)
    for ajeno in (None, "docs/PHASE11_VIEW_CHAIN.md", "app.py", "clinical_core/notas.txt", "runtime_shadow.py"):
        assert puerta._of_this_tree(ajeno) is False, ajeno
    for propia in ("clinical_core/derived.py", "clinical_core/integration.py", "clinical_core/state.py"):
        assert puerta._of_this_tree(propia) is True, propia
    for propio in a7.OWN:
        assert puerta._of_this_tree(propio) is False, propio


def test_c3_ninguna_etapa_revierte_mas_que_sus_propias_inserciones():
    """La reparación **no** le dio a una etapa la tabla de otra: eso era el remedio prescrito y no hizo falta.

    Se comprueba **sobre la fuente**, que es donde se puede comprobar: la decisión de las dos puertas
    (`_of_this_tree`) no nombra `REVERSAL` en ninguna de las siete etapas —pregunta por la forma del nombre y por
    `OWN`—, así que ninguna etapa necesita, ni puede usar, la tabla de otra. Que dos etapas declaren pares sobre el
    **mismo** archivo es normal y previo: cada una declara los suyos.
    """
    import ast

    for n in range(1, 8):
        fuente = (RAIZ / "clinical_core" / f"amendment_{n}.py").read_text(encoding="utf-8")
        metodos = [nodo for nodo in ast.walk(ast.parse(fuente))
                   if isinstance(nodo, ast.FunctionDef) and nodo.name == "_of_this_tree"]
        assert metodos, f"amendment_{n}.py no declara la decisión de las puertas"
        for metodo in metodos:
            nombres = {x.id for x in ast.walk(metodo) if isinstance(x, ast.Name)}
            assert "REVERSAL" not in nombres, f"amendment_{n}.py: la decisión mira la tabla de reversión"
            assert nombres & {"OWN", "_NEW_FILES"}, f"amendment_{n}.py: la decisión no excluye lo propio"

    assert set(a7.LISTING_REVERSAL) == {f"clinical_core/amendment_{n}.py" for n in range(1, 7)}
    assert "clinical_core/amendment_7.py" not in a7.REVERSAL, "su propio módulo va en OWN, no en la tabla"
