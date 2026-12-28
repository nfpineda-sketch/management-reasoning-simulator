"""Los bloques obligatorios de verificación: que el selector no se equivoque, medido sobre casos reales.

Punto 7 del mandato del 2026-12-28. El selector decide qué correr; estas pruebas comprueban que decide bien, que
falla cerrado cuando no sabe y que las regresiones nunca se negocian.
"""
from __future__ import annotations

import pathlib

import pytest

import test_verification_blocks_analysis as vb


# == A · los bloques existen y lo que corren son archivos reales =================================================
def test_a1_los_tres_bloques_estan_declarados():
    assert set(vb.BLOQUES) == {vb.BLOQUE_CENSO, vb.BLOQUE_CURRICULAR, vb.BLOQUE_REGRESIONES}
    assert set(vb.CONTENIDO) == set(vb.BLOQUES)


@pytest.mark.parametrize("bloque", vb.BLOQUES)
def test_a2_todo_lo_que_un_bloque_corre_existe_en_el_arbol(bloque):
    for archivo in vb.CONTENIDO[bloque]:
        assert pathlib.Path(archivo).is_file(), (bloque, archivo)


def test_a3_el_bloque_curricular_cubre_las_dos_capas_que_pide_el_mandato():
    """Complementario al nivel 2 fisiológico: la cadena curricular y el Management Trace."""
    archivos = vb.CONTENIDO[vb.BLOQUE_CURRICULAR]
    assert any("clinical_trace" in a for a in archivos)
    assert any("curricular" in a for a in archivos)


# == B · la fiabilidad, medida sobre lo que pasó de verdad ======================================================
@pytest.mark.parametrize("caso", vb.CASOS_REALES, ids=lambda c: c["nombre"][:40])
def test_b1_el_selector_acierta_en_cada_caso_real(caso):
    """Cinco cambios de esta jornada, dos de los cuales rompieron una guarda de verdad. El selector pide el bloque
    caro exactamente en los que lo rompieron y no en los otros dos."""
    pedidos = vb.bloques_para(caso["rutas"], caso["nuevas"])
    assert (vb.BLOQUE_CENSO in pedidos) == caso["rompio_la_guarda"], (caso["nombre"], pedidos)


def test_b2_los_tres_casos_que_rompieron_la_guarda_dan_su_razon():
    rotos = [c for c in vb.CASOS_REALES if c["rompio_la_guarda"]]
    assert len(rotos) == 3
    for c in rotos:
        razones = vb.bloques_para(c["rutas"], c["nuevas"])[vb.BLOQUE_CENSO]
        assert razones and all(":" in r for r in razones), (c["nombre"], razones)


# == C · falla cerrado ==========================================================================================
def test_c1_una_ruta_que_no_sabe_clasificar_exige_todos_los_bloques():
    """La parte que importa: cuando el selector no puede demostrar que un cambio es inocuo, pide todo. No pedir
    nada por no saber es exactamente el modo en que una guarda se queda sin correr."""
    pedidos = vb.bloques_para(("algun/sitio/raro.conf",))
    assert set(pedidos) == set(vb.BLOQUES), pedidos
    assert any(vb.RAZON_DESCONOCIDA in r for r in pedidos[vb.BLOQUE_CENSO])


def test_c2_las_regresiones_se_piden_siempre_incluso_sin_ningun_cambio():
    pedidos = vb.bloques_para(())
    assert vb.BLOQUE_REGRESIONES in pedidos
    assert "siempre antes de publicar" in pedidos[vb.BLOQUE_REGRESIONES]


def test_c3_ningun_documento_generado_esta_en_la_lista_de_inocuas():
    """`TD-549` se rompió por anexar texto a mano a un documento generado. Que uno de ésos entre en `INOCUAS`
    reabriría el mismo defecto, así que se comprueba."""
    assert set(vb.GENERADOS) & set(vb.INOCUAS) == set()


def test_c4_las_inocuas_son_pocas_y_todas_existen():
    assert len(vb.INOCUAS) <= 4
    for ruta in vb.INOCUAS:
        assert pathlib.Path(ruta).is_file(), ruta


# == D · los documentos generados, comprobados contra su generador real =========================================
@pytest.mark.parametrize("documento,generador", sorted(vb.GENERADOS.items()))
def test_d1_cada_documento_generado_nombra_un_generador_que_existe(documento, generador):
    modulo, funcion = generador.rsplit(".", 1)
    assert pathlib.Path(documento).is_file(), documento
    importado = __import__(modulo)
    assert hasattr(importado, funcion), generador


def test_d2_tocar_un_documento_generado_pide_el_bloque_caro():
    for documento in vb.GENERADOS:
        pedidos = vb.bloques_para((documento,))
        assert vb.BLOQUE_CENSO in pedidos, documento
        assert any(vb.RAZON_GENERADO in r for r in pedidos[vb.BLOQUE_CENSO]), documento


# == E · las economías son reales y están acotadas ==============================================================
def test_e1_un_arnes_con_prefijo_test_no_pide_el_bloque_caro():
    """La economía que el mandato autoriza: añadir un arnés `test_` no mueve el censo, medido en `TD-551` y
    `TD-552`, así que no obliga a los 80 segundos del bloque caro."""
    pedidos = vb.bloques_para(("test_lo_que_sea.py",), ("test_lo_que_sea.py",))
    assert vb.BLOQUE_CENSO not in pedidos, pedidos


def test_e2_pero_un_modulo_raiz_nuevo_si_lo_pide():
    pedidos = vb.bloques_para(("lo_que_sea.py",), ("lo_que_sea.py",))
    assert vb.BLOQUE_CENSO in pedidos
    assert any(vb.RAZON_MODULO_RAIZ in r for r in pedidos[vb.BLOQUE_CENSO])


def test_e3_editar_un_modulo_raiz_que_ya_existia_lo_pide_por_el_grafo_no_por_el_censo():
    """Distinción medida: el censo lo mueve añadir o borrar, no editar. El grafo sí puede moverlo una edición, y por
    eso el bloque se pide igual, pero con **otra** razón: la honestidad del motivo importa para poder afinarlo."""
    pedidos = vb.bloques_para(("runtime_shadow_families.py",), ())
    assert vb.BLOQUE_CENSO in pedidos
    razones = pedidos[vb.BLOQUE_CENSO]
    assert any(vb.RAZON_APP in r for r in razones), razones
    assert not any(vb.RAZON_MODULO_RAIZ in r for r in razones), razones


def test_e4_el_nucleo_y_el_lector_siempre_piden_el_bloque():
    for ruta in ("clinical_core/derived.py", "family_parser.py", "active_order_context.py"):
        pedidos = vb.bloques_para((ruta,), ())
        assert vb.BLOQUE_CENSO in pedidos, ruta
        assert any(vb.RAZON_NUCLEO in r for r in pedidos[vb.BLOQUE_CENSO]), ruta


# == F · las órdenes que devuelve son ejecutables ===============================================================
def test_f1_las_ordenes_usan_el_interprete_de_referencia_y_nombran_archivos_reales():
    ordenes = vb.ordenes(("clinical_core/derived.py", "curricular_registry.py"), ())
    assert ordenes, ordenes
    for orden in ordenes:
        assert orden.startswith("python3.11 "), orden
        for pieza in orden.split():
            if pieza.endswith(".py"):
                assert pathlib.Path(pieza).is_file(), (orden, pieza)


def test_f2_las_regresiones_van_siempre_al_final():
    ordenes = vb.ordenes(("clinical_core/derived.py",), ())
    assert ordenes[-1] == "python3.11 run_regressions.py", ordenes
