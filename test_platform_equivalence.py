"""El mecanismo de equivalencia multiplataforma, comprobado donde se rompería.

Lo que estas pruebas protegen, y por qué cada una tiene su control:

* **Una clase que exige exactitud no admite ningún límite**, por pequeña que sea la diferencia. Es la frontera
  donde una tolerancia encubierta entraría, así que se comprueba con la diferencia más pequeña posible: un entero
  que cambia en 1, un booleano que se invierte, un valor que pasa a ausente.
* **Una magnitud que difiere no está aprobada ni reprobada.** El veredicto es ternario a propósito, y hay una
  prueba cuyo único trabajo es comprobar que `SOLO_MAGNITUDES_DIFIEREN` no se lee como un aprobado y que el módulo
  **no propone ningún límite** —ni global, ni por tipo—.
* **El reparto por tipo de magnitud no se agrega.** Un número único para todas las magnitudes sería la tolerancia
  global que el mandato prohíbe por su nombre.
* **Estructura no es magnitud:** una hoja que existe en una plataforma y no en la otra, o que cambia de clase, es
  una violación, no una diferencia numérica.
* **El módulo no escribe nada**, y en particular no toca ningún registro sellado.
"""
from __future__ import annotations

import ast
import importlib.util
import math
import struct
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_platform_equivalence_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("equivalencia_de_plataforma_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


M = _cargar()


def _par(a: dict, b: dict):
    return M.comparar(M.instantanea(a, nombre="a"), M.instantanea(b, nombre="b"))


# -- A. lo exacto no admite límite ----------------------------------------------------------------------------------
@pytest.mark.parametrize("clave, uno, otro", [
    ("verdict", "ACCEPT", "ACCEPT_WITH_LIMITATION"),
    ("status", "CANDIDATE", "CERTIFIED"),
    ("events", ["bolus"], ["bolus "]),
    ("transition", "AWAKE", "DROWSY"),
    ("invariant_pass", True, False),
    ("order_count", 3, 4),
    ("mental_status", "Alerta", "Somnoliento"),
])
def test_a1_cualquier_diferencia_de_una_clase_exacta_es_violacion(clave, uno, otro):
    resultado = _par({clave: uno}, {clave: otro})
    assert resultado["veredicto"] == "VIOLACION_DE_EXACTITUD", resultado
    assert resultado["magnitudes_que_difieren"] == [], "una clase exacta nunca se cuenta como magnitud"


def test_a2_la_diferencia_mas_pequena_posible_tambien_lo_es():
    """Un entero que cambia en 1 es la diferencia más pequeña que un estado categórico puede tener, y basta."""
    assert _par({"order_count": 3}, {"order_count": 4})["veredicto"] == "VIOLACION_DE_EXACTITUD"


def test_a3_un_valor_que_pasa_a_ausente_es_violacion():
    """`ausencia` está entre las clases que exigen exactitud: que algo deje de estar no es una magnitud."""
    resultado = _par({"controlled_at": 30}, {"controlled_at": None})
    assert resultado["veredicto"] == "VIOLACION_DE_EXACTITUD", resultado


def test_a4_control_lo_identico_no_inventa_violaciones():
    """Sin este control, todas las de arriba pasarían con un comparador que dijera siempre violación."""
    registro = {"verdict": "ACCEPT", "events": ["bolus", "transfusion"], "y": 0.5493061443340549,
                "invariant_pass": True, "controlled_at": None}
    resultado = _par(registro, dict(registro))
    assert resultado["veredicto"] == "IDENTICOS", resultado
    assert resultado["violaciones"] == [] and resultado["magnitudes_que_difieren"] == []


# -- B. una magnitud que difiere no está aprobada ni reprobada --------------------------------------------------------
def test_b1_una_magnitud_que_difiere_da_el_tercer_veredicto_y_queda_medida():
    uno, otro = 0.5493061443340549, math.nextafter(0.5493061443340549, 1.0)
    resultado = _par({"target_needed": uno}, {"target_needed": otro})
    assert resultado["veredicto"] == "SOLO_MAGNITUDES_DIFIEREN", resultado
    assert resultado["violaciones"] == []
    [medida] = resultado["magnitudes_que_difieren"]
    assert medida["ulp"] == 1, medida
    assert 0 < medida["relativa"] < 1e-15, medida


def test_b2_ese_veredicto_dice_en_su_propio_texto_que_no_aprueba_nada():
    resultado = _par({"target_needed": 1.0}, {"target_needed": 1.0000000000000002})
    assert resultado["veredicto"] == "SOLO_MAGNITUDES_DIFIEREN"
    assert "no aprueba nada" in resultado["significa"], resultado["significa"]
    assert resultado["limites"] == {}, "el mecanismo no declara ningún límite"


def test_b3_ningun_tipo_de_magnitud_trae_un_limite_propuesto():
    resultado = _par({"y": 1.0, "rho": 2.0}, {"y": 1.0000000000000002, "rho": 2.0000000000000004})
    assert set(resultado["por_tipo_de_magnitud"]) == {"y", "rho"}
    for nombre, grupo in resultado["por_tipo_de_magnitud"].items():
        assert grupo["limite_propuesto"] is None, nombre


def test_b4_el_reparto_es_por_tipo_y_no_agregado():
    """Un número único para todas las magnitudes sería la tolerancia global que el mandato prohíbe por su nombre."""
    resultado = _par({"y": 1.0, "rho": 10.0, "sbp": 90.0},
                     {"y": 1.0000000000000002, "rho": 10.000000000000002, "sbp": 90.00000000000001})
    assert len(resultado["por_tipo_de_magnitud"]) == 3
    assert "ulp_maximo" in resultado["por_tipo_de_magnitud"]["y"]
    assert not any(clave in resultado for clave in ("ulp_global", "relativa_global", "tolerancia"))


def test_b5_el_codigo_no_contiene_ninguna_comparacion_con_un_umbral():
    """Por lectura del código, no por confianza: ningún `< tolerancia`, ningún `abs(...) <= algo`, ninguna constante
    que se parezca a un límite aceptado."""
    arbol = ast.parse(RUTA.read_text(encoding="utf-8"))
    sospechosas = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Compare):
            for op in nodo.ops:
                if isinstance(op, (ast.Lt, ast.LtE)) and any(
                        isinstance(c, ast.Constant) and isinstance(c.value, float) and 0 < c.value < 1
                        for c in nodo.comparators):
                    sospechosas.append(ast.unparse(nodo))
    assert sospechosas == [], sospechosas


# -- C. la aritmética del ULP ------------------------------------------------------------------------------------
def test_c1_un_paso_representable_es_un_ulp():
    for valor in (0.5, 1.0, 1e-8, 1e8, 0.9999):
        assert M.ulp_entre(valor, math.nextafter(valor, math.inf)) == 1, valor


def test_c2_el_conteo_cruza_el_cero_sin_romperse():
    """El patrón de bits de un negativo no es monótono: sin llevarlo al espacio ordenado, cruzar el cero daría una
    cifra absurda."""
    assert M.ulp_entre(-0.0, 0.0) == 1
    assert M.ulp_entre(math.nextafter(0.0, -math.inf), math.nextafter(0.0, math.inf)) == 3


def test_c3_lo_que_no_es_un_flotante_finito_no_tiene_ulp():
    for a, b in ((1, 2), (True, False), ("a", "b"), (float("nan"), 1.0), (math.inf, 1.0), (None, 1.0)):
        assert M.ulp_entre(a, b) is None, (a, b)


def test_c4_dos_flotantes_iguales_con_signo_distinto_del_cero_no_son_el_mismo_valor():
    """`-0.0 == 0.0` en Python, así que la comparación por valor sola los daría por idénticos. El patrón de bits los
    distingue, y por eso la instantánea lo lleva."""
    resultado = _par({"deficit": 0.0}, {"deficit": -0.0})
    assert resultado["veredicto"] == "SOLO_MAGNITUDES_DIFIEREN", resultado
    assert struct.pack("<d", 0.0) != struct.pack("<d", -0.0)


# -- D. estructura no es magnitud ---------------------------------------------------------------------------------
def test_d1_una_hoja_que_falta_en_una_plataforma_es_violacion():
    resultado = _par({"y": 1.0, "rho": 2.0}, {"y": 1.0})
    assert resultado["veredicto"] == "VIOLACION_DE_EXACTITUD", resultado
    assert any("una sola de las dos" in v["motivo"] for v in resultado["violaciones"]), resultado["violaciones"]


def test_d2_una_hoja_que_cambia_de_clase_es_violacion():
    """Si en una plataforma `y` es 1.0 y en otra es la cadena «1.0», no es una magnitud que difiere: es otra cosa."""
    resultado = _par({"y": 1.0}, {"y": "1.0"})
    assert resultado["veredicto"] == "VIOLACION_DE_EXACTITUD", resultado
    assert any(v["motivo"] == "la clase de la hoja no es la misma" for v in resultado["violaciones"])


def test_d3_una_lista_mas_larga_es_estructura_y_no_pasa_por_magnitud():
    resultado = _par({"events": ["a"]}, {"events": ["a", "b"]})
    assert resultado["veredicto"] == "VIOLACION_DE_EXACTITUD"
    assert resultado["magnitudes_que_difieren"] == []


# -- E. sobre los registros reales, y sin tocarlos -----------------------------------------------------------------
def test_e1_un_registro_real_es_identico_a_si_mismo():
    """Control de que el mecanismo no inventa diferencias sobre un registro de verdad, con sus cientos de hojas."""
    from clinical_core import asthma_distress_migration as am
    # `RECORD` es la RUTA del registro sellado, no su contenido: `desde_json` lo abre en sólo lectura.
    una = M.desde_json(am.RECORD, nombre="asma")
    resultado = M.comparar(una, M.desde_json(am.RECORD, nombre="asma"))
    assert resultado["veredicto"] == "IDENTICOS", resultado["violaciones"][:3]
    assert resultado["hojas_comparadas"] > 50, resultado["hojas_comparadas"]


def test_e2_la_instantanea_trae_la_plataforma_que_puede_cambiar_un_digito():
    from clinical_core import oxygenation_link as om
    una = M.desde_json(om.RECORD, nombre="oxigenacion")
    for clave in ("libc", "libc_version", "python", "maquina", "float_repr_style"):
        assert clave in una["plataforma"], clave


def test_e3_la_comparacion_dice_si_las_dos_instantaneas_vienen_de_la_misma_maquina():
    """Comparar una máquina consigo misma no mide equivalencia multiplataforma, y el informe tiene que decirlo."""
    from clinical_core import oxygenation_link as om
    una = M.desde_json(om.RECORD)
    assert M.comparar(una, M.desde_json(om.RECORD))["misma_plataforma"] is True
    otra = M.desde_json(om.RECORD)
    otra["plataforma"] = dict(otra["plataforma"], libc_version="2.43")
    assert M.comparar(una, otra)["misma_plataforma"] is False


def test_e4_el_modulo_no_escribe_nada():
    """Ni un `write_text`, ni un `open(..., 'w')`, ni un `json.dump` a archivo: un mecanismo de medición que
    modificara un registro sellado sería exactamente lo que el mandato prohíbe."""
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("write_text(", "write_bytes(", "json.dump(", ".unlink(", "shutil."):
        assert prohibido not in fuente, prohibido
    for nodo in ast.walk(ast.parse(fuente)):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "open":
            modos = [a.value for a in nodo.args[1:] if isinstance(a, ast.Constant)]
            assert all("r" in str(m) and "w" not in str(m) for m in modos), ast.unparse(nodo)
