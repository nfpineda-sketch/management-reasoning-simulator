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
    assert set(vb.BLOQUES) == {vb.BLOQUE_CENSO, vb.BLOQUE_CURRICULAR, vb.BLOQUE_AISLAMIENTO, vb.BLOQUE_REGRESIONES}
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


def test_b2_cada_caso_que_rompio_la_guarda_da_su_razon():
    rotos = [c for c in vb.CASOS_REALES if c["rompio_la_guarda"]]
    # El número se DERIVA del material y no se fija: al añadir un caso real medido, fijarlo obligaba a tocar la
    # prueba, y una prueba que hay que tocar para que pase deja de proteger. Lo que importa es que haya casos de los
    # dos signos y que cada roto dé su razón.
    assert rotos and len(rotos) < len(vb.CASOS_REALES), [c["nombre"] for c in vb.CASOS_REALES]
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


def test_d3_el_bloque_que_guarda_un_documento_generado_se_anade_y_no_resta(): 
    """`GUARDA_DE` es una adición: el documento sigue pidiendo el bloque caro, y además pide el que contiene su
    guarda byte a byte. Sin la adición, tocar a mano el tercer documento generado correría 80 segundos del bloque
    caro y **no** correría la prueba que lo habría cazado."""
    for documento, bloque in vb.GUARDA_DE.items():
        assert documento in vb.GENERADOS, documento
        assert bloque in vb.BLOQUES, bloque
        pedidos = vb.bloques_para((documento,))
        assert vb.BLOQUE_CENSO in pedidos, documento
        assert bloque in pedidos, documento
        assert any(vb.RAZON_GUARDA_PROPIA in r for r in pedidos[bloque]), documento


def test_d4_la_guarda_que_cada_documento_nombra_corre_de_verdad_en_ese_bloque():
    """Y no es una etiqueta: el archivo que compara el documento con su generador tiene que estar en el contenido
    del bloque que `GUARDA_DE` nombra."""
    for documento, bloque in vb.GUARDA_DE.items():
        generador = vb.GENERADOS[documento].rsplit(".", 1)[0]
        arnes = generador.replace("_analysis", "") + ".py"
        assert arnes in vb.CONTENIDO[bloque], (documento, arnes, vb.CONTENIDO[bloque])
        assert pathlib.Path(arnes).is_file(), arnes
        texto = pathlib.Path(arnes).read_text(encoding="utf-8")
        assert documento.rsplit("/", 1)[-1] in texto or "DOCUMENTO" in texto, arnes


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


# -- G. el PROCESO los exige, no el párrafo de la skill (`TD-557`) -------------------------------------------------
#: El mandato del 2026-12-28 pide que los bloques «queden exigidos y comprobados por el proceso de verificación
#: correspondiente» y no dependan «únicamente de instrucciones escritas en una skill». Eso vive ahora en
#: `suite_particionada.py`, el verificador real. Se importa por ruta porque es un script de la skill y no un módulo
#: raíz: el censo de `test_integration_cost.py` no lo cuenta ni debe contarlo.
def _verificador():
    import importlib.util
    import pathlib
    ruta = pathlib.Path(".claude/skills/verificar-y-entregar/scripts/suite_particionada.py")
    assert ruta.exists(), "el verificador de la skill no está donde la §5bis dice"
    spec = importlib.util.spec_from_file_location("suite_particionada_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_g1_el_verificador_calcula_los_bloques_el_mismo_y_no_los_lee_de_un_texto():
    """No basta con que la skill lo diga: el proceso tiene que preguntarle al selector y comprobarlo."""
    v = _verificador()
    for nombre in ("rutas_del_candidato", "bloques_exigidos", "bloques_cubiertos"):
        assert callable(getattr(v, nombre)), nombre
    assert v.TODOS_LOS_BLOQUES == (v.BLOQUE_CENSO, v.BLOQUE_CURRICULAR, v.BLOQUE_AISLAMIENTO, v.BLOQUE_REGRESIONES)
    # y son LOS MISMOS cuatro nombres que el selector del repositorio, no una copia que pueda desviarse
    import test_verification_blocks_analysis as selector
    assert set(v.TODOS_LOS_BLOQUES) == set(selector.BLOQUES)


def test_g2_una_corrida_que_no_cubre_un_bloque_exigido_queda_incompleta():
    """La comprobación tiene MORDIDA: faltar un bloque cambia el resultado, no sólo una línea del informe."""
    v = _verificador()
    sin_nada = v.bloques_cubiertos(v.TODOS_LOS_BLOQUES, [], None)
    assert sin_nada["completo"] is False and set(sin_nada["faltan"]) == set(v.TODOS_LOS_BLOQUES)
    solo_censo = v.bloques_cubiertos(v.TODOS_LOS_BLOQUES, ["test_integration_cost.py"], None)
    assert solo_censo["cubiertos"][v.BLOQUE_CENSO] is True and solo_censo["completo"] is False
    # las regresiones sólo cuentan si terminaron BIEN: un código distinto de cero no las cubre
    rojas = v.bloques_cubiertos((v.BLOQUE_REGRESIONES,), [], {"codigo_salida": 1})
    assert rojas["completo"] is False
    verdes = v.bloques_cubiertos((v.BLOQUE_REGRESIONES,), [], {"codigo_salida": 0})
    assert verdes["completo"] is True


def test_g3_si_el_selector_no_se_puede_importar_se_exigen_los_tres():
    """Falla cerrado por partida doble: el selector ya falla cerrado, y si ni siquiera carga, tampoco se pasa."""
    import pathlib
    v = _verificador()
    inexistente = pathlib.Path("/tmp/no-hay-repositorio-aqui-" + "x" * 12)
    dicho = v.bloques_exigidos(inexistente, ("lo_que_sea.py",))
    assert dicho["bloques"] == v.TODOS_LOS_BLOQUES
    assert "NO IMPORTABLE" in dicho["selector"]


def test_g4_el_verificador_corre_las_regresiones_el_mismo_y_omitirlas_es_visible():
    """El bloque que la §5bis declara «siempre, sin excepción» lo ejecuta el proceso, y saltárselo se ve."""
    import pathlib
    texto = pathlib.Path(".claude/skills/verificar-y-entregar/scripts/suite_particionada.py").read_text("utf-8")
    assert '"run_regressions.py"' in texto, "el verificador no corre las regresiones por sí mismo"
    assert "--omitir-regresiones" in texto and "INCOMPLETA" in texto
    # y el resultado final depende de los bloques, no sólo de las fallas de pytest
    assert 'and bloques["completo"]' in texto


def test_g5_el_renombrado_cuenta_sus_dos_rutas_y_no_se_pierde_ninguna():
    """Un renombrado que saca un módulo raíz de su sitio tiene que pedir el bloque caro por el ORIGEN también."""
    v = _verificador()
    rutas = v.rutas_del_candidato([" M familia.py", "?? phase6_mechanisms/nuevo.py",
                                   'R  "viejo nombre.py" -> nuevo_nombre.py', "   ", "A  otro.py"])
    assert rutas == ("familia.py", "phase6_mechanisms/nuevo.py", "viejo nombre.py", "nuevo_nombre.py", "otro.py")
