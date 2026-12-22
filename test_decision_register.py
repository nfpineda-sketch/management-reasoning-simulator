"""El registro único de decisiones pendientes, comprobado contra el estado del repositorio.

Lo que estas pruebas protegen, y es exactamente lo que el apartado 8 del mandato del 2026-12-22 describió como el
defecto a evitar: «algunas decisiones todavía describen problemas anteriores a los últimos estudios».

* Toda deuda que una fila cita **existe** en el registro de deuda. Una cita rota es una fila que nadie puede seguir.
* Ninguna fila se apoya en una deuda **ya CERRADA**. Es la forma precisa en que una decisión envejece: el problema
  que describe ya se resolvió y la fila sigue pidiendo que lo decidas.
* Todo documento citado **existe**. El registro es un punto de entrada; un enlace muerto lo deja de ser.
* Cada fila lleva **los seis campos** que el mandato nombra, con su nombre y en su orden. Sin los seis, la fila no
  responde lo que el mandato pide que responda.
* Una fila repetida es una **reformulación declarada**, no una duplicación silenciosa: la sección que la repite
  tiene que decir que la de arriba no se reescribe.

Y lo que estas pruebas NO hacen: juzgar si una recomendación es buena, si una decisión vale la pena o si una
magnitud es correcta. Eso es juicio clínico y no es de una prueba.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_decision_register_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("registro_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


R = _cargar()


# -- A. las citas apuntan a algo que existe -------------------------------------------------------------------
def test_a1_toda_deuda_citada_existe_en_el_registro_de_deuda():
    informe = R.envejecimiento()
    assert informe["deudas_que_no_existen"] == [], informe["deudas_que_no_existen"]
    assert informe["deudas_citadas"] >= 20, informe["deudas_citadas"]   # control: no mide sobre un registro vacío


def test_a2_ninguna_fila_se_apoya_en_una_deuda_ya_cerrada():
    """El envejecimiento, dicho con precisión: si la deuda que una fila cita está CERRADA, la fila describe un
    problema anterior y hay que reformularla o retirarla."""
    informe = R.envejecimiento()
    assert informe["deudas_ya_cerradas"] == [], (
        "estas filas citan deuda ya cerrada y describen un problema anterior:", informe["deudas_ya_cerradas"])


def test_a3_todo_documento_citado_existe():
    informe = R.envejecimiento()
    assert informe["documentos_que_no_existen"] == [], informe["documentos_que_no_existen"]
    assert informe["documentos_citados"] >= 10, informe["documentos_citados"]


def test_a4_control_la_lectura_de_deuda_cerrada_distingue_cerrada_de_abierta():
    """Control de `test_a2`: sin él, la prueba pasaría con un lector que nunca encontrara ninguna cerrada."""
    deuda = R.deuda_del_repositorio()
    assert len(deuda["cerradas"]) >= 20, len(deuda["cerradas"])
    assert set(deuda["cerradas"]) <= set(deuda["entradas"])
    assert len(deuda["entradas"]) > len(deuda["cerradas"]), "tiene que haber deuda abierta además de la cerrada"


# -- B. cada fila responde las seis preguntas del mandato -------------------------------------------------------
def test_b1_los_bloques_detallados_llevan_los_seis_campos_en_su_orden():
    faltan = {nombre: campos for nombre, campos in R.bloques_largos().items()
              if [c for c in campos if c in R.CAMPOS] != list(R.CAMPOS)}
    assert faltan == {}, faltan


def test_b2_las_tablas_de_seis_campos_llevan_esa_cabecera_exacta():
    cabeceras = R.cabeceras_de_tabla()
    assert cabeceras, "no se encontró ninguna tabla de filas"
    esperada = ["Fila", *R.CAMPOS]
    for fila in cabeceras:
        assert fila == esperada, fila


def test_b3_hay_filas_de_los_dos_formatos_y_ninguna_se_pierde():
    f = R.filas()
    assert len(f["largas"]) >= 8 and len(f["tabla"]) >= 15, (len(f["largas"]), len(f["tabla"]))
    assert len(f["todas"]) >= 25, len(f["todas"])


# -- C. una fila repetida es una reformulación declarada ---------------------------------------------------------
def test_c1_toda_fila_repetida_vive_en_una_seccion_que_lo_declara():
    """Repetir un identificador es legítimo cuando una medición posterior cambia la forma de la decisión, y la
    sección lo dice. Repetirlo en silencio es la duplicación conceptual que el mandato manda eliminar."""
    texto = R.REGISTRO.read_text(encoding="utf-8")
    repetidas = R.filas(texto)["repetidas"]
    if not repetidas:
        pytest.skip("ninguna fila repetida en este estado del registro")
    import re as _re
    secciones = [(m.start(), m.group(0)) for m in _re.finditer(r"^### .*$", texto, _re.M)]
    for nombre in repetidas:
        # la ÚLTIMA aparición es la vigente; la sección que la contiene tiene que declarar que la anterior no se
        # reescribe. Se busca desde el encabezado de esa sección, no en una ventana de caracteres, para que la
        # lectura no dependa de la longitud de la fila.
        ultima = texto.rfind(f"| `{nombre}` ")
        inicio = max((pos for pos, _ in secciones if pos < ultima), default=0)
        encabezado = texto[inicio:ultima]
        assert any(frase in encabezado for frase in ("no se reescriben", "no se reescribe", "reformulada",
                                                     "cambió de forma", "en qué estado quedan")), (nombre, encabezado[:300])


def test_c2_el_registro_dice_que_no_sustituye_al_decision_file():
    """La separación que el apartado 8 preserva: el Decision File asienta lo decidido, éste lista lo que no lo está."""
    texto = R.REGISTRO.read_text(encoding="utf-8")
    assert "COLA_DECISIONES_AI_ADVISOR.md" in texto
    # el registro escribe «las que **no** lo están», con el énfasis dentro de la frase: se compara sin marcas
    llano = texto.replace("**", "").replace("*", "")
    assert "no lo están" in llano or "no lo está" in llano, llano[-400:]


# -- D. lo que este archivo no se permite ------------------------------------------------------------------------
def test_d1_esta_capa_no_escribe_nada():
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("write_text(", "write_bytes(", "json.dump(", ".unlink(", "shutil."):
        assert prohibido not in fuente, prohibido


def test_d2_no_juzga_ninguna_recomendacion():
    """Una prueba que afirmara que una recomendación es buena estaría asignando, y la IA nunca asigna."""
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("puntaje", "score", "ranking", "aprobad", "correcta"):
        assert prohibido not in fuente.lower().replace("comprobar", "").replace("comprueba", ""), prohibido
