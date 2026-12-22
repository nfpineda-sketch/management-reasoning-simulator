"""La huella numérica de la plataforma, comprobada en las dos direcciones.

Una huella que no distinga una máquina de otra sería peor que ninguna: diría «es la referencia» siempre y mandaría a
buscar la causa a otra parte. Cada aserción de aquí tiene su control.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import math
import struct
import subprocess
import sys
from pathlib import Path

import pytest
from _pytest.outcomes import Skipped

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_numeric_reference_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("referencia_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


N = _cargar()


def _funciones_que_el_nucleo_usa() -> set:
    """Las funciones de `math` que `clinical_core/` llama de verdad, por AST y no por una lista escrita a mano."""
    usadas = set()
    for fuente in sorted((RAIZ / "clinical_core").glob("*.py")):
        arbol = ast.parse(fuente.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute)
                    and isinstance(nodo.func.value, ast.Name) and nodo.func.value.id == "math"):
                usadas.add(nodo.func.attr)
    return usadas


#: El motivo con el que se omite una afirmación sobre ESTA máquina cuando no es el entorno de referencia. El token
#: `MRS_NUMERIC_REFERENCE_ENVIRONMENT` está declarado en `OMISION_POR_CONFIGURACION` del ejecutor escalonado, así que
#: una omisión con este motivo SIGUE impidiendo el verde: la garantía no se afloja, sólo deja de leerse como un
#: defecto del código. La condición 10 de la compuerta de la integral lo dice aparte, con su evidencia.
MOTIVO_FUERA_DE_LA_REFERENCIA = (
    "MRS_NUMERIC_REFERENCE_ENVIRONMENT: esta máquina no es el entorno de referencia para la verificación exacta")


def _solo_en_la_referencia():
    """Para las aserciones que hablan de ESTA máquina, no de la huella. Fuera de la referencia se omiten, nombrando
    cuántas evaluaciones difieren y cuáles: una línea clara en vez de un diff ilegible, y sin verde falso."""
    veredicto = N.es_la_referencia()
    if not veredicto["es_la_referencia"]:
        pytest.skip(f"{MOTIVO_FUERA_DE_LA_REFERENCIA} — "
                    f"{veredicto['cuantas_difieren']} evaluaciones difieren "
                    f"({[d['prueba'] for d in veredicto['pruebas_que_difieren']]}), "
                    f"plataforma: {veredicto['plataforma_que_difiere']}")
    return veredicto


# -- A. la huella cubre lo que hay que cubrir ----------------------------------------------------------------------
#: Las funciones de `math` que NO dependen de la biblioteca matemática de la plataforma, cada una con su razón. Todo
#: lo demás que el núcleo llame de `math` se exige en la huella. La primera versión de esta prueba hacía lo
#: contrario —intersecaba contra una lista de trascendentes escrita a mano— y por eso dejó fuera `atanh`, que el
#: núcleo llama en `target_needed` y en la cota de `hr_shock` (`TD-273`). Exigir desde el complemento es lo que
#: convierte el olvido en una falla: una función nueva que no esté exenta rompe esta prueba hasta que se cubra.
EXENTAS = {
    # exactas por definición: manipulan el bit o el exponente, sin aproximar nada
    "floor", "ceil", "trunc", "fabs", "copysign", "ldexp", "frexp", "modf", "ulp", "nextafter",
    # predicados: devuelven un booleano, no un flotante
    "isnan", "isinf", "isfinite", "isclose",
    # aritmética exactamente redondeada de CPython, no de libm: suma compensada y producto de multiplicaciones
    "fsum", "prod",
    # enteras
    "gcd", "lcm", "factorial", "comb", "perm", "isqrt",
}


def test_a1_cubre_toda_funcion_de_math_que_el_nucleo_usa_y_no_esta_exenta():
    """Derivada del núcleo y del propio `math`: si mañana usa `asinh`, `erf` o `gamma`, esta prueba lo dice."""
    usadas = _funciones_que_el_nucleo_usa()
    assert usadas, "si el núcleo no llamara a `math`, esta huella no haría falta"
    desconocidas = {n for n in usadas if not hasattr(math, n)}
    assert not desconocidas, f"el AST encontró llamadas a math.* que no existen en math: {sorted(desconocidas)}"
    exigidas = usadas - EXENTAS
    assert exigidas, "alguna tiene que quedar: si no, la exención se tragó la prueba entera"
    faltan = exigidas - set(N.FUNCIONES)
    assert not faltan, f"el núcleo usa funciones que la huella no cubre: {sorted(faltan)}"
    # Y el control: toda función declarada tiene al menos una prueba, porque declararla no es medirla.
    probadas = {nombre for nombre, _ in N.PRUEBAS}
    assert set(N.FUNCIONES) <= probadas


def test_a1b_atanh_esta_cubierta_y_cerca_del_uno_donde_el_nucleo_la_evalua():
    """La que faltaba, por su nombre: `atanh` y los puntos donde su derivada no está acotada."""
    assert "atanh" in N.FUNCIONES
    argumentos = {arg for nombre, arg in N.PRUEBAS if nombre == "atanh"}
    assert argumentos & {0.99, 0.999, 0.9999}, "sin puntos pegados al 1 no se mide lo que amplifica"
    assert 1.0 in argumentos, "el borde del dominio se registra, no se esconde"
    assert N.valores()["atanh(1.0)"].startswith("ValueError"), "y se registra como error de dominio"


def test_a2_una_funcion_que_el_nucleo_usara_y_la_huella_no_cubriera_se_detecta(monkeypatch):
    """Control negativo de la de arriba, sobre el mecanismo y no sobre el árbol real."""
    monkeypatch.setattr(N, "FUNCIONES", ("exp",))
    assert (_funciones_que_el_nucleo_usa() - EXENTAS) - set(N.FUNCIONES), \
        "con la huella recortada, debe quedar alguna función sin cubrir"


def test_a2b_control_una_exencion_no_puede_tapar_una_trascendente(monkeypatch):
    """Si `atanh` se declarara exenta, la prueba de cobertura dejaría de exigirla: se comprueba el mecanismo."""
    assert "atanh" in _funciones_que_el_nucleo_usa() - EXENTAS, \
        "`atanh` tiene que estar entre las EXIGIDAS, no entre las exentas"


# -- B. el hexadecimal es exacto, que es por lo que se compara así --------------------------------------------------
def test_b1_el_hexadecimal_distingue_flotantes_que_el_decimal_corto_podria_confundir():
    uno = 0.1 + 0.2
    otro = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", uno))[0] + 1))[0]
    assert uno != otro, "deben ser flotantes distintos, a un ULP"
    assert uno.hex() != otro.hex(), "y el hexadecimal debe distinguirlos"
    assert float.fromhex(uno.hex()) == uno, "y ser reversible sin pérdida"


def test_b2_el_mismo_flotante_da_siempre_el_mismo_hexadecimal():
    assert {math.exp(-0.5).hex() for _ in range(50)} == {math.exp(-0.5).hex()}


# -- C. la referencia, y qué pasa cuando no se cumple ---------------------------------------------------------------
def test_c1_esta_maquina_es_el_entorno_de_referencia():
    """Es una AFIRMACIÓN sobre este contenedor, y se quiere que falle en voz alta en una máquina que no lo sea: una
    línea clara en vez de veinticuatro diffs de diccionarios ilegibles."""
    veredicto = _solo_en_la_referencia()
    assert veredicto["es_la_referencia"], json.dumps(
        {k: veredicto[k] for k in ("digesto_aqui", "digesto_de_referencia", "cuantas_difieren",
                                   "pruebas_que_difieren", "plataforma_que_difiere")}, indent=1, ensure_ascii=False)
    assert veredicto["cuantas_difieren"] == 0 and not veredicto["plataforma_que_difiere"]


def test_c2_un_solo_ultimo_bit_distinto_rompe_la_huella_y_queda_nombrado(monkeypatch):
    """El control que la hace útil: se mueve UN valor de referencia un ULP y la huella tiene que decir cuál."""
    valores = dict(N.REFERENCIA_VALORES)
    clave = "exp(-0.5)"
    assert clave in valores, "la rejilla debe incluir este argumento"
    original = float.fromhex(valores[clave])
    movido = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", original))[0] + 1))[0]
    valores[clave] = movido.hex()
    # El control mide el DELTA y no el total: en una máquina que no es la referencia ya hay diferencias propias, y
    # exigir «exactamente 1» hacía fallar este control precisamente donde más falta hace. Medido el 2026-12-22 en
    # GitHub Actions: 2 diferencias de base, las dos de `atanh`, así que el total era 3.
    antes = N.es_la_referencia()["cuantas_difieren"]
    monkeypatch.setattr(N, "REFERENCIA_VALORES", valores)
    monkeypatch.setattr(N, "REFERENCIA_DIGESTO", "no-es-el-digesto-de-esta-maquina")
    veredicto = N.es_la_referencia()
    assert veredicto["es_la_referencia"] is False
    assert veredicto["cuantas_difieren"] == antes + 1, (antes, veredicto["cuantas_difieren"])
    assert clave in [d["prueba"] for d in veredicto["pruebas_que_difieren"]]


def test_c3_el_digesto_se_deriva_de_los_valores_y_no_es_una_constante_suelta():
    import hashlib
    h = N.huella()
    assert h["digesto"] == hashlib.sha256(json.dumps(h["valores"], sort_keys=True).encode()).hexdigest()
    # Que el digesto de ESTA máquina sea el de la referencia es otra afirmación, y es la de `test_c1`: mezclarlas
    # aquí hacía que una prueba sobre la DERIVACIÓN fallara en cualquier máquina que no fuera la referencia.
    assert h["cuantas_pruebas"] == len(N.PRUEBAS) > 50
    # Sin repetidos: dos pares iguales colapsarían en la misma clave y el número declarado dejaría de ser el medido.
    assert len(set(N.PRUEBAS)) == len(N.PRUEBAS)


def test_c4_la_plataforma_de_referencia_se_declara_entera_y_se_compara_campo_a_campo(monkeypatch):
    actual = N.plataforma()
    assert set(N.REFERENCIA_PLATAFORMA) <= set(actual)
    monkeypatch.setattr(N, "REFERENCIA_PLATAFORMA", {**N.REFERENCIA_PLATAFORMA, "libc_version": "2.31"})
    monkeypatch.setattr(N, "REFERENCIA_DIGESTO", "otro")
    veredicto = N.es_la_referencia()
    assert veredicto["plataforma_que_difiere"]["libc_version"] == {"referencia": "2.31", "aqui": actual["libc_version"]}



def test_c5_fuera_de_la_referencia_la_afirmacion_se_omite_y_nombra_lo_que_difiere(monkeypatch):
    """Control del mecanismo: en una máquina que no es la referencia, la afirmación sobre ESTA máquina se omite con
    el motivo declarado, y el motivo dice cuántas evaluaciones difieren y cuáles. No es un verde: es una omisión."""
    valores = dict(N.REFERENCIA_VALORES)
    # Se mueve una evaluación en la que TODAS las plataformas medidas coinciden. La primera versión movía
    # `atanh(0.5)`, que es justamente una de las dos que glibc 2.43 ya da distinta: moverla la hacía COINCIDIR con
    # la de allí, así que desaparecía de la lista de diferencias y el control fallaba en GitHub Actions.
    clave = "exp(-0.5)"
    assert clave in valores, "la rejilla debe cubrir este argumento"
    original = float.fromhex(valores[clave])
    movido = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", original))[0] + 1))[0]
    valores[clave] = movido.hex()
    monkeypatch.setattr(N, "REFERENCIA_VALORES", valores)
    monkeypatch.setattr(N, "REFERENCIA_DIGESTO", "no-es-el-digesto-de-esta-maquina")
    with pytest.raises(Skipped) as omitida:
        _solo_en_la_referencia()
    motivo = str(omitida.value)
    assert MOTIVO_FUERA_DE_LA_REFERENCIA.split(":")[0] in motivo
    assert clave in motivo, "la omisión tiene que nombrar qué evaluación difiere, no sólo que algo difiere"
    # Y el delta, no el total: en una máquina que ya difiere por su cuenta, el total no es 1.
    assert N.es_la_referencia()["cuantas_difieren"] >= 1


def test_c6_esa_omision_sigue_impidiendo_el_verde_en_el_ejecutor():
    """Lo que hace que `test_c5` no sea una puerta de atrás: el token está en `OMISION_POR_CONFIGURACION` del
    ejecutor escalonado, así que una omisión con ese motivo deja la corrida NO satisfactoria, igual que una prueba
    de PostgreSQL que no pudo correr. Si alguien lo quitara de allí, esta prueba lo dice."""
    ruta = RAIZ / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "verificacion.py"
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    declarados = None
    for nodo in ast.walk(arbol):
        if (isinstance(nodo, ast.Assign) and len(nodo.targets) == 1
                and isinstance(nodo.targets[0], ast.Name)
                and nodo.targets[0].id == "OMISION_POR_CONFIGURACION"):
            declarados = {e.value for e in nodo.value.elts if isinstance(e, ast.Constant)}
    assert declarados is not None, "el ejecutor ya no declara `OMISION_POR_CONFIGURACION`"
    token = MOTIVO_FUERA_DE_LA_REFERENCIA.split(":")[0]
    assert token in declarados, f"{token} no está entre los motivos que impiden el verde: {sorted(declarados)}"

# -- D. lo que la huella NO es ---------------------------------------------------------------------------------------
def test_d1_no_lee_el_repositorio_ni_llama_a_nadie():
    """Sólo biblioteca estándar y sólo cálculo: ni fisiología, ni archivos, ni red, ni IA."""
    arbol = ast.parse(RUTA.read_text(encoding="utf-8"))
    importados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            importados.add(nodo.module.split(".")[0])
    assert importados <= {"__future__", "hashlib", "json", "math", "platform", "sys"}, sorted(importados)
    # Lo que se prohíbe son las LLAMADAS y los IMPORTS, no las palabras: la primera versión de esta prueba buscaba
    # la cadena «clinical_core» en el texto y la encontraba en el propio docstring, que explica por qué existe el
    # archivo. Una prohibición por texto convierte una explicación en un fallo.
    llamadas = {nodo.func.id for nodo in ast.walk(arbol)
                if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)}
    for prohibida in ("open", "eval", "exec", "compile", "__import__"):
        assert prohibida not in llamadas, prohibida
    # No hay lista negra de nombres de método, y es deliberado: tres intentos de hacerla marcaron cosas legítimas
    # —`clinical_core` en el propio docstring que explica el archivo, `dict.get`, y `platform.system()`—. Prohibir
    # por NOMBRE es la misma clase de error que prohibir por texto. Lo que de verdad cierra la puerta es el conjunto
    # de imports de arriba: con sólo `math`, `json`, `hashlib`, `platform` y `sys`, no hay con qué leer un archivo
    # ni abrir una conexión, haya el método que haya. Lo único que se prohíbe aparte son las llamadas que crean
    # capacidades de la nada.
    importaciones_dinamicas = {nodo.func.attr for nodo in ast.walk(arbol)
                               if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute)
                               and nodo.func.attr in ("import_module", "spec_from_file_location", "module_from_spec")}
    assert not importaciones_dinamicas, importaciones_dinamicas


def test_d2_no_declara_ninguna_tolerancia_ni_ninguna_equivalencia_clinica():
    """La huella compara BIT A BIT. Si alguna vez apareciera aquí una comparación aproximada, esto lo dice."""
    texto = RUTA.read_text(encoding="utf-8")
    for prohibido in ("isclose", "rel_tol", "abs_tol", "approx", "round(", "tolerancia_global"):
        assert prohibido not in texto, prohibido


def test_d3_el_modulo_no_cuenta_como_modulo_de_aplicacion():
    """Lleva el prefijo `test_` a propósito: un módulo raíz nuevo movería un conteo que un registro sellado fija."""
    spec = importlib.util.spec_from_file_location("tp", RAIZ / "test_tone_pathway_analysis.py")
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    assert RUTA.name not in tp.application_modules()
    assert Path(__file__).name not in tp.application_modules()


def test_d4_la_huella_se_calcula_igual_en_un_proceso_nuevo():
    """Determinismo: dos procesos distintos, el mismo digesto. Si dependiera del estado del intérprete, no serviría."""
    programa = (
        "import importlib.util, json;"
        f"spec = importlib.util.spec_from_file_location('n', {str(RUTA)!r});"
        "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m);"
        "print(m.huella()['digesto'])")
    salida = subprocess.run([sys.executable, "-c", programa], capture_output=True, text=True, cwd=RAIZ)
    assert salida.returncode == 0, salida.stderr[-2000:]
    # Contra el digesto de ESTE proceso, no contra el de la referencia: lo que se mide es el determinismo entre dos
    # procesos de la misma máquina, y eso vale en cualquiera. La identidad con la referencia la afirma `test_c1`.
    assert salida.stdout.strip() == N.huella()["digesto"]


# -- E. la amplificación de `atanh`, medida en vez de supuesta ------------------------------------------------------
#
# El diagnóstico controlado medía dos cosas y dejaba una tercera sin medir: que `atanh` difiere entre glibc 2.39 y
# 2.43 en 2 de 160 evaluaciones (1 ULP cada una), y que la magnitud `y` del registro del asma difería hasta 32 ULP.
# Lo que faltaba era el puente: **por qué 1 ULP de entrada se convierte en decenas de ULP de salida**. Decir «se
# amplifica» sin la cifra es exactamente el tipo de afirmación que este repositorio no acepta.
#
# Medido el 2026-12-22 perturbando `math.atanh` en **exactamente 1 ULP** y volviendo a derivar las filas reales:
# en **23 de 25** casos `y` se mueve 0, 1 o 2 ULP —amplificación ~1, como corresponde a multiplicar por una
# constante—, y en **uno**, `acs_70f_left_main`, se mueve **64 ULP**. El amplificador no es la multiplicación: es
# la **resta** `target_needed(...) - existing_target` de `rows_at`, cuando los dos operandos casi coinciden. Ahí
# `target(lo) = 0,484160…` y `p = 0,475926…` dan `y_lo = 0,008234…`: el resultado es **58,8 veces menor** que el
# operando, y 58,8 es el factor que convierte 1 ULP en ~64.
CASO_QUE_AMPLIFICA = "acs_70f_left_main"
AMPLIFICACION_MEDIDA = 64


def _ulps_entre(a: float, b: float) -> int:
    import struct
    bits = lambda x: struct.unpack("<q", struct.pack("<d", x))[0]          # noqa: E731
    orden = lambda v: v if v >= 0 else -(v & 0x7FFFFFFFFFFFFFFF) - 1       # noqa: E731
    return abs(orden(bits(a)) - orden(bits(b)))


def _filas_con_y_sin_perturbar():
    """Las filas reales derivadas dos veces: con `atanh` y con `atanh` movido 1 ULP. No toca `clinical_core/`."""
    import math as _math
    from clinical_core import asthma_distress_migration as am
    c, ev, existing = am._constants(), am.evidence(), am.existing_targets()
    k = am.K_POINTS[0]
    real = _math.atanh
    buenas = am.rows_at(k, ev, existing, c)
    _math.atanh = lambda x: _math.nextafter(real(x), _math.inf)
    try:
        malas = am.rows_at(k, ev, existing, c)
    finally:
        _math.atanh = real
    assert _math.atanh is real, "la perturbación tiene que deshacerse pase lo que pase"
    return buenas, malas


def test_e1_un_ulp_de_atanh_mueve_y_y_la_amplificacion_no_es_uniforme():
    buenas, malas = _filas_con_y_sin_perturbar()
    movidos = {caso: max(_ulps_entre(buenas[caso]["y"][i], malas[caso]["y"][i]) for i in (0, 1))
               for caso in buenas}
    assert max(movidos.values()) >= AMPLIFICACION_MEDIDA, movidos
    assert movidos[CASO_QUE_AMPLIFICA] >= AMPLIFICACION_MEDIDA, movidos[CASO_QUE_AMPLIFICA]
    pequenos = [caso for caso, n in movidos.items() if n <= 2]
    assert len(pequenos) >= 20, f"la amplificación grande es la excepción, no la regla: {movidos}"


def test_e2_el_amplificador_es_la_resta_y_no_la_multiplicacion():
    """La cifra que explica el 64: el resultado es decenas de veces menor que el operando del que se resta."""
    from clinical_core import asthma_distress_migration as am
    c, ev, existing = am._constants(), am.evidence(), am.existing_targets()
    filas = am.rows_at(am.K_POINTS[0], ev, existing, c)
    caso = ev["cases"][CASO_QUE_AMPLIFICA]
    operando = am.target_needed(caso["hr"], min(am.I_HR[1], caso["hr"]), c)
    resultado = filas[CASO_QUE_AMPLIFICA]["y"][0]
    assert resultado > 0.0, "sin resultado positivo no hay cancelación que medir"
    razon = operando / resultado
    assert 50.0 < razon < 70.0, razon
    # y la amplificación medida tiene que ser del mismo orden que esa razón, no de otro
    assert abs(razon - AMPLIFICACION_MEDIDA) < 20.0, (razon, AMPLIFICACION_MEDIDA)


def test_e3_control_donde_no_hay_resta_no_hay_amplificacion():
    """Control: en los casos cuyo `existing_target` es cero no hay nada que restar, y `y` se mueve 1 ULP o menos."""
    from clinical_core import asthma_distress_migration as am
    buenas, malas = _filas_con_y_sin_perturbar()
    sin_resta = [caso for caso, r in buenas.items() if r["existing_target"] == 0.0]
    assert len(sin_resta) >= 15, len(sin_resta)
    for caso in sin_resta:
        peor = max(_ulps_entre(buenas[caso]["y"][i], malas[caso]["y"][i]) for i in (0, 1))
        assert peor <= 2, (caso, peor)


def test_e4_la_perturbacion_no_deja_rastro():
    """Lo que esta serie no puede permitirse: dejar `math.atanh` parcheado para el resto de la corrida."""
    import math as _math
    antes = _math.atanh
    _filas_con_y_sin_perturbar()
    assert _math.atanh is antes
    assert _math.atanh(0.5) == antes(0.5)
