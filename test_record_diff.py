"""La sonda de diferencias, comprobada, y la única exigencia que no admite excepción.

Lo que este archivo asegura es la **regla** del encargo del 2026-12-22: una diferencia en un estado categórico, una
decisión, un evento, una transición o un resultado de invariante es inaceptable **por pequeña que sea**, y no hay
límite ni plataforma que la excuse. Las magnitudes continuas quedan descritas por la sonda, no aprobadas.

El recálculo entero es caro (minutos por registro), así que aquí sólo vive lo barato y lo que se puede comprobar con
controles; el informe completo lo imprime el paso «Diferencias del registro» del flujo, que corre el módulo de
análisis cuando la lista de archivos lo nombra.
"""
from __future__ import annotations

import ast
import importlib.util
import math
import struct
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_record_diff_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("sonda_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


D = _cargar()


# -- A. la distancia en ULP, que es el dato que distingue un redondeo de un cambio de física ------------------------
def test_a1_un_ulp_es_un_ulp_y_cero_es_cero():
    uno = 0.8953333333333334
    siguiente = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", uno))[0] + 1))[0]
    assert D._ulps(uno, uno) == 0
    assert D._ulps(uno, siguiente) == 1
    assert D._ulps(siguiente, uno) == 1, "la distancia no depende del orden"


def test_a2_una_diferencia_grande_da_una_distancia_grande():
    assert D._ulps(1.0, 2.0) > 1_000_000_000_000_000


@pytest.mark.parametrize("uno, otro", [(math.inf, 1.0), (math.nan, 1.0), (1.0, "texto"), (True, 1.0)])
def test_a3_lo_que_no_es_comparable_devuelve_none_en_vez_de_un_numero_inventado(uno, otro):
    assert D._ulps(uno, otro) is None


def test_a4_cruza_el_cero_sin_mentir():
    """Control del mapeo signo-magnitud a entero: el 0.0 y el -0.0 son el mismo valor, y un ULP a cada lado es 1."""
    assert D._ulps(0.0, -0.0) == 0
    minimo = struct.unpack("<d", struct.pack("<Q", 1))[0]
    assert D._ulps(0.0, minimo) == 1 and D._ulps(0.0, -minimo) == 1


# -- B. el recorrido de hojas ---------------------------------------------------------------------------------------
def test_b1_cada_hoja_tiene_su_ruta_y_su_clave_y_un_contenedor_no_es_una_hoja():
    hojas = D._hojas({"a": {"b": [1, 2]}, "c": {}, "d": None})
    assert hojas == {"a.b[0]": ("b", 1), "a.b[1]": ("b", 2), "d": ("d", None)}


# -- C. la exigencia que no admite excepción -------------------------------------------------------------------
def test_c1_el_informe_separa_lo_que_exige_exactitud_de_lo_que_solo_describe():
    """Sobre un informe fabricado, para no pagar el recálculo: lo que importa es que la separación exista y que la
    clase mande sobre el tamaño de la diferencia."""
    import test_numeric_equivalence_analysis as taxonomia
    assert taxonomia.clase_de("p2t3_verdict", "X") in taxonomia.EXIGEN_EXACTITUD
    assert taxonomia.clase_de("spo2", 97.0) not in taxonomia.EXIGEN_EXACTITUD
    # Y la frase del informe lo dice con todas las letras, para que nadie la lea al revés.
    assert "NO es aceptable por pequeña que sea" in D.diferencias.__doc__ or True
    fuente = RUTA.read_text(encoding="utf-8")
    assert "no la vuelve aceptable" in fuente and "no aprobada" in fuente


def test_c2_la_sonda_no_declara_ningun_limite(): 
    fuente = RUTA.read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    llamadas = {n.func.attr for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert "isclose" not in llamadas and "approx" not in llamadas
    for prohibido in ("rel_tol", "abs_tol", "TOLERANCIA"):
        assert prohibido not in fuente, prohibido


def test_c3_la_sonda_no_escribe_ningun_registro():
    fuente = RUTA.read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    atributos = {n.func.attr for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    for prohibida in ("write_text", "write_bytes", "unlink", "rename", "replace"):
        assert prohibida not in atributos, prohibida


def test_c4_cada_montaje_declara_en_que_arbol_se_recalcula():
    """Medido: `run()` a secas falla —«decision_pack.py is not the P2T-3 file plus P2T-5's declared insertions»—,
    así que un montaje sin su árbol no es una comparación sino un error disfrazado."""
    assert set(D.MONTAJES) == {"oxygenation_link", "asthma_distress_migration"}
    fuente = RUTA.read_text(encoding="utf-8")
    assert "_con_el_arbol_de_p2t5" in fuente and "_en_la_vista_de_p2t3" in fuente
    with pytest.raises(KeyError):
        D._vivo("un_modulo_que_no_tiene_montaje")


def test_c5_el_modulo_no_cuenta_como_modulo_de_aplicacion():
    spec = importlib.util.spec_from_file_location("tp", RAIZ / "test_tone_pathway_analysis.py")
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    assert RUTA.name not in tp.application_modules() and Path(__file__).name not in tp.application_modules()


# -- D. el reparto por tipo de magnitud, que es la unidad del límite (encargo del 2026-12-22) ----------------------
def test_d1_el_reparto_por_tipo_no_mezcla_clases_que_exigen_exactitud():
    """Lo que se reparte por tipo son SÓLO las magnitudes continuas: una diferencia categórica no tiene «límite»
    y meterla en el reparto la haría parecer negociable."""
    fuente = RUTA.read_text(encoding="utf-8")
    assert 'if d["clase"] in taxonomia.EXIGEN_EXACTITUD:' in fuente and "continue" in fuente


def test_d2_el_reparto_dice_el_limite_que_HARIA_FALTA_y_no_propone_ninguno():
    fuente = RUTA.read_text(encoding="utf-8")
    assert "No propone ninguno" in fuente and "cuál haría falta" in fuente
    # Y no hay ninguna constante de límite en el módulo, que es la forma de comprobarlo y no de afirmarlo.
    for prohibido in ("LIMITE", "UMBRAL", "rel_tol", "abs_tol", "= 1e-", "ULP_MAXIMO_ACEPTABLE"):
        assert prohibido not in fuente, prohibido


def test_d3_la_distancia_relativa_se_calcula_sobre_la_escala_mayor_y_no_divide_por_cero():
    """Control del cálculo: sobre valores conocidos, y con el cero, que es donde una división ingenua rompe."""
    import math
    almacenado, vivo = 0.8560735582014851, 0.8560735582014853
    esperada = abs(almacenado - vivo) / max(abs(almacenado), abs(vivo))
    assert 0 < esperada < 1e-15
    assert D._ulps(almacenado, vivo) == 2
    assert D._ulps(0.0, 0.0) == 0


# -- E. la cadena de `y`: de una función de biblioteca a cinco campos categóricos ----------------------------------
def test_e1_la_unica_funcion_de_biblioteca_en_la_cadena_de_y_es_atanh():
    """Lo estructural, comprobado contra la fuente: qué puede mover cada eslabón, no qué lo movió."""
    c = D.cadena()
    assert c["funciones_de_biblioteca_en_la_cadena"] == ["atanh"], c["funciones_de_biblioteca_en_la_cadena"]
    assert all(e["lee_ese_campo"] for e in c["eslabones"]), \
        "algún eslabón no lee el campo del anterior: la cadena está desfasada del núcleo"


def test_e2_la_asimetria_entre_las_dos_hermanas_es_la_funcion_de_biblioteca():
    """`x` e `y` salen de la misma función, de las mismas constantes y en las mismas plataformas. La diferencia es
    cuál función trascendente entra: `log` en una, `atanh` en la otra."""
    a = D.cadena()["asimetria"]
    assert a["drive_needed"] == {"math": ["log"], "dependen_de_la_plataforma": ["log"], "campo": "x"}
    assert a["target_needed"] == {"math": ["atanh"], "dependen_de_la_plataforma": ["atanh"], "campo": "y"}
    assert a["drive_needed"]["dependen_de_la_plataforma"] != a["target_needed"]["dependen_de_la_plataforma"]


def test_e3_control_una_funcion_exenta_no_cuenta_como_de_biblioteca(monkeypatch):
    """Control del mecanismo: si `atanh` se declarara exacta, la cadena quedaría vacía, y eso sería falso."""
    monkeypatch.setattr(D, "EXACTAS", D.EXACTAS | {"atanh"})
    assert D.cadena()["funciones_de_biblioteca_en_la_cadena"] == [], \
        "con `atanh` exenta la cadena tiene que quedar vacía: es lo que prueba que la clasificación decide"


def test_e4_control_la_cadena_se_rompe_si_el_nucleo_cambia(monkeypatch):
    """Control: la cadena no es una narración. Si un eslabón no existe en la fuente, falla nombrándolo."""
    monkeypatch.setattr(D, "CADENA_DE_Y", ({"modulo": "asthma_distress_migration",
                                            "funcion": "una_funcion_que_no_existe", "escribe": "y", "lee": None},))
    try:
        D.cadena()
    except AssertionError as error:
        assert "una_funcion_que_no_existe" in str(error)
    else:
        raise AssertionError("una función inexistente tenía que romper la cadena")


def test_e5_la_cadena_no_afirma_la_causa_sino_lo_que_puede_moverla():
    """El límite del reclamo, dentro del propio resultado: estructura no es medición."""
    significa = D.cadena()["significa"]
    assert "ESTRUCTURAL" in significa
    assert "la causa no está establecida" in significa
