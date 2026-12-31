"""Los bloques obligatorios de verificación: que el selector no se equivoque, medido sobre casos reales.

Punto 7 del mandato del 2026-12-28. El selector decide qué correr; estas pruebas comprueban que decide bien, que
falla cerrado cuando no sabe y que las regresiones nunca se negocian.
"""
from __future__ import annotations

import pathlib

import pytest

import test_verification_blocks_analysis as vb


# == A · los bloques existen y lo que corren son archivos reales =================================================
def test_a1_los_seis_bloques_estan_declarados():
    assert set(vb.BLOQUES) == {vb.BLOQUE_CENSO, vb.BLOQUE_CURRICULAR, vb.BLOQUE_AISLAMIENTO, vb.BLOQUE_DOCUMENTOS,
                               vb.BLOQUE_LECTORES, vb.BLOQUE_REGRESIONES}
    assert set(vb.CONTENIDO) == set(vb.BLOQUES)
    # y ninguno esta vacio: un bloque sin contenido se pediria y no correria nada, que es como `TD-866` paso
    for bloque in vb.BLOQUES:
        assert vb.CONTENIDO[bloque], bloque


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
def test_b1_el_selector_pide_EL_ARCHIVO_de_la_guarda_que_cada_caso_real_rompio(caso):
    """Cambios que ocurrieron de verdad, y lo que se mide es el ARCHIVO, no el nombre del bloque.

    *[2026-12-31, `TD-866`: antes esta prueba comprobaba que el selector pidiera `BLOQUE_CENSO`. Era más débil de
    lo que parecía: ese bloque corre **un** archivo, `test_integration_cost.py`, así que pedirlo no hacía correr la
    guarda de `docs/PHASE4_FAMILY_PRIORITIES.md` —el documento cuya desincronización abrió `TD-866`—. Ahora cada
    caso declara **qué guarda rompió** y la prueba comprueba que el selector haga correr ese archivo. Un caso que no
    rompió ninguna sigue comprobándose por el lado contrario: que no pida el bloque caro.]*"""
    pedidos = vb.bloques_para(caso["rutas"], caso["nuevas"])
    archivos = vb.archivos_que_pide(caso["rutas"], caso["nuevas"])
    guarda = caso.get("guarda_que_rompio")
    if caso["rompio_la_guarda"]:
        assert guarda, caso["nombre"]
        assert guarda in archivos, (caso["nombre"], guarda, sorted(archivos))
        if caso.get("pide_el_censo", True):
            assert vb.BLOQUE_CENSO in pedidos, (caso["nombre"], pedidos)
    else:
        assert guarda is None and vb.BLOQUE_CENSO not in pedidos, (caso["nombre"], pedidos)


def test_b2_cada_caso_que_rompio_la_guarda_da_su_razon():
    rotos = [c for c in vb.CASOS_REALES if c["rompio_la_guarda"] and c.get("pide_el_censo", True)]
    # El número se DERIVA del material y no se fija: al añadir un caso real medido, fijarlo obligaba a tocar la
    # prueba, y una prueba que hay que tocar para que pase deja de proteger. Lo que importa es que haya casos de los
    # dos signos y que cada roto dé su razón.
    assert rotos and len(rotos) < len(vb.CASOS_REALES), [c["nombre"] for c in vb.CASOS_REALES]
    for c in rotos:
        razones = vb.bloques_para(c["rutas"], c["nuevas"])[vb.BLOQUE_CENSO]
        assert razones and all(":" in r for r in razones), (c["nombre"], razones)


# == C · falla cerrado ==========================================================================================
def test_c1_una_ruta_que_no_sabe_clasificar_exige_todos_los_bloques():  # noqa: D401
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


def test_c5_lo_que_se_retiro_de_inocuas_nombra_la_guarda_que_mueve_y_el_selector_la_pide():
    """`TD-867`: el mandato de cierre mandó retirar de `INOCUAS` lo que se demostró que mueve una guarda.

    Las dos que tenía se midieron una por una —tocar el archivo, ver caer la guarda, restaurar— y las dos la mueven,
    así que la lista quedó **vacía**. Esta prueba exige las tres cosas a la vez: que ninguna retirada siga dentro,
    que cada una nombre la guarda que mueve y el archivo exista, y que el selector de hoy **pida ese archivo**.
    """
    assert vb.RETIRADAS_DE_INOCUAS, "si no hay retiradas, esta prueba no mide nada"
    for ruta, dato in vb.RETIRADAS_DE_INOCUAS.items():
        assert ruta not in vb.INOCUAS, ruta
        assert ruta in vb.INOCUAS_ANTERIOR, (ruta, "no estaba en la lista de ayer: la evidencia no cuadra")
        archivo = dato["guarda_que_mueve"].split("::")[0]
        assert pathlib.Path(archivo).is_file(), archivo
        assert dato["por_que"] and dato["como_se_midio"], ruta
        assert archivo in vb.archivos_que_pide((ruta,)), (ruta, archivo)


# == D · los documentos generados, comprobados contra su generador real =========================================
@pytest.mark.parametrize("documento,generador", sorted(vb.GENERADOS.items()))
def test_d1_cada_documento_generado_nombra_un_generador_que_existe(documento, generador):
    import importlib

    modulo, funcion = generador.rsplit(".", 1)
    assert pathlib.Path(documento).is_file(), documento
    importado = importlib.import_module(modulo)          # import_module y no __import__: `a.b` devolvia `a`
    assert callable(getattr(importado, funcion, None)), generador


def test_d2_tocar_un_documento_generado_hace_correr_SU_guarda():
    """*[2026-12-31, `TD-866`: antes se exigía `BLOQUE_CENSO` para los cuatro documentos declarados. Medido, eso no
    hacía correr la guarda de quince de los dieciocho: el bloque del censo corre **un** archivo. Lo que se exige
    ahora es lo que de verdad protege el documento —que su propia guarda entre en lo que hay que correr— y el bloque
    caro **sólo** para los que la sonda de crecimiento demuestra que miden el árbol.]*"""
    for documento, dato in vb.dd.GENERADOS.items():
        archivos = vb.archivos_que_pide((documento,))
        guarda = dato["guarda"].split("::")[0]
        assert guarda in archivos, (documento, guarda, sorted(archivos))
        pedidos = vb.bloques_para((documento,))
        assert any(vb.RAZON_GENERADO in r for razones in pedidos.values() for r in razones), documento
        assert (vb.BLOQUE_CENSO in pedidos) == (documento in vb.MUEVE_EL_CENSO), (documento, pedidos)


def test_d3_el_bloque_caro_se_pide_solo_a_los_que_miden_el_arbol_y_eso_esta_medido():
    """La economía que esta línea añade, y su límite: `MUEVE_EL_CENSO` sale de la sonda de crecimiento, no de una
    opinión. Si alguien lo escribiera a mano, la prueba de la sonda lo caza."""
    assert set(vb.MUEVE_EL_CENSO) <= set(vb.GENERADOS), vb.MUEVE_EL_CENSO
    assert vb.MUEVE_EL_CENSO == tuple(sorted(vb.dd.CRECIMIENTO_MEDIDO["un_modulo_raiz_nuevo_mueve"]))
    for documento in vb.MUEVE_EL_CENSO:
        assert vb.BLOQUE_CENSO in vb.bloques_para((documento,)), documento
    fuera = [d for d in vb.GENERADOS if d not in vb.MUEVE_EL_CENSO]
    assert fuera, "si todos midieran el arbol, la distincion no distinguiria nada"
    for documento in fuera:
        assert vb.BLOQUE_CENSO not in vb.bloques_para((documento,)), documento


def test_d4_la_guarda_que_cada_documento_nombra_corre_de_verdad_en_ese_bloque():
    """Y no es una etiqueta: el archivo que compara el documento con su generador tiene que estar en el contenido
    del bloque que `GUARDA_DE` nombra, y la prueba que el censo nombra tiene que existir **en ese archivo**."""
    for documento, bloque in vb.GUARDA_DE.items():
        archivo, nombre = vb.dd.GENERADOS[documento]["guarda"].split("::")
        assert bloque in vb.BLOQUES, (documento, bloque)
        assert archivo in vb.CONTENIDO[bloque], (documento, archivo, vb.CONTENIDO[bloque])
        assert pathlib.Path(archivo).is_file(), archivo
        texto = pathlib.Path(archivo).read_text(encoding="utf-8")
        assert f"def {nombre}(" in texto, (archivo, nombre)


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
    assert v.TODOS_LOS_BLOQUES == (v.BLOQUE_CENSO, v.BLOQUE_CURRICULAR, v.BLOQUE_AISLAMIENTO, v.BLOQUE_DOCUMENTOS,
                                   v.BLOQUE_LECTORES, v.BLOQUE_REGRESIONES)
    # y son LOS MISMOS seis nombres que el selector del repositorio, no una copia que pueda desviarse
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


# -- H. las cinco clases del mandato de cierre, con su control positivo en LAS DOS direcciones --------------------
# «Autorizo actualizar el selector de bloques de verificación para que incluya las guardas correspondientes cuando se
# modifican: adaptadores · registro de deuda técnica · registro único de decisiones · generadores de documentos ·
# matrices de integración» (mandato del 2026-12-31). Lo que sigue lo **mide**: por cada clase, que el selector de hoy
# haga correr la guarda y que el selector congelado de la cabeza anterior **no** la hiciera correr. Declararlo no
# habría demostrado nada: un selector que pidiera todo siempre pasaría la mitad de esta prueba.
def test_h1_las_cinco_clases_del_mandato_tienen_su_control():
    assert {c["clase"] for c in vb.CONTROLES_POSITIVOS} == set(vb.dd.CLASES_DEL_MANDATO)
    assert len(vb.CONTROLES_POSITIVOS) == len(vb.dd.CLASES_DEL_MANDATO) == 5


@pytest.mark.parametrize("control", vb.CONTROLES_POSITIVOS, ids=lambda c: c["clase"])
def test_h2_el_selector_muerde_en_cada_clase_y_antes_no_mordia(control):
    """Las dos direcciones, medidas sobre el árbol: hoy la pide, ayer no la pedía."""
    medido = vb.muerde(control)
    assert medido["hoy_la_pide"] is True, (control["clase"], control["guarda"])
    assert medido["ayer_la_pedia"] is False, (control["clase"], control["guarda"],
                                             "si ayer ya la pedia, este control no mide nada")
    assert pathlib.Path(control["guarda"]).is_file(), control["guarda"]
    assert pathlib.Path(control["ruta"]).exists(), control["ruta"]


def test_h3_la_ruta_de_cada_clase_es_de_esa_clase_y_el_selector_lo_dice():
    for control in vb.CONTROLES_POSITIVOS:
        assert control["clase"] in vb.clase_del_mandato(control["ruta"]), control


def test_h3_control_una_ruta_que_no_es_de_ninguna_clase_no_pide_el_bloque_de_documentos():
    """El contraste que hace no vacuo lo anterior: si el bloque se pidiera siempre, no distinguiria nada."""
    assert vb.clase_del_mandato("app.py") == ()
    assert vb.BLOQUE_DOCUMENTOS not in vb.bloques_para(("app.py",), ())
    assert vb.BLOQUE_DOCUMENTOS not in vb.bloques_para(("docs/PHASE3_SHARED_COORDINATES.md",), ())
    assert vb.BLOQUE_DOCUMENTOS not in vb.bloques_para(("test_lo_que_sea.py",), ("test_lo_que_sea.py",))


def test_h4_el_selector_congelado_es_el_de_ayer_y_no_una_copia_del_de_hoy():
    """Si el congelado fuera igual al de hoy, los controles de arriba serían una tautología. Se mide la diferencia."""
    distintos = [c["ruta"] for c in vb.CONTROLES_POSITIVOS
                 if vb.archivos_que_pide((c["ruta"],)) != vb.archivos_que_pide((c["ruta"],),
                                                                               selector=vb.bloques_para_anterior)]
    assert len(distintos) == len(vb.CONTROLES_POSITIVOS), distintos
    assert vb.INOCUAS_ANTERIOR and not vb.INOCUAS
    # ADAPTADO el 2026-12-31 al integrar: 18 -> 19 documentos generados, porque la resolución de `TD-842` entró
    # en una línea paralela con un documento generado propio, y el censo por AST lo descubrió --que es su
    # trabajo--. Lo que esta línea protege es que el selector CONGELADO no sea una copia del de hoy, y eso se
    # sigue comprobando igual: 4 contra 19 difieren tanto como 4 contra 18.
    assert len(vb.GENERADOS_ANTERIOR) == 4 and len(vb.GENERADOS) == 19


def test_h5_lo_que_hay_que_regenerar_sale_del_selector_y_una_medicion_sellada_nunca_entra():
    """`TD-867` pedía automatizar la regeneración: antes hace falta que algo sepa **qué** hay que regenerar."""
    afectados = vb.documentos_afectados(("docs/REGISTRO_DEUDA_TECNICA.md",))
    assert "docs/PHASE12_RECONCILIACION_SUCESORA.md" in afectados, afectados
    for documento in vb.dd.NO_SE_REGENERAN:
        assert documento not in vb.documentos_afectados((documento,)), documento
    # y la orden de regeneración va ANTES de las guardas que la comprobarían
    ordenes = vb.ordenes(("docs/REGISTRO_DEUDA_TECNICA.md",))
    assert ordenes[0] == vb.dd.REGENERACION, ordenes
    assert not vb.documentos_afectados(("app.py",)), "una ruta que no alimenta ningun documento no pide regenerar"


# -- I. `TD-861`: la heurística de bytes del ejecutor, medida en vez de supuesta -----------------------------------
# El ejecutor decide qué archivo recibe una base de datos **leyendo los bytes del archivo** en busca de
# `MRS_TEST_POSTGRES_URL`, así que una fixture heredada por importación o por `conftest.py` no se la lleva. La
# reparación propia es preguntarle a pytest qué fixtures resuelve cada archivo, y **no** se hace aquí: `TD-932` la
# deja declarada con su costo. Lo que sí entra es la medición que dice si el defecto MUERDE hoy, y la guarda que lo
# dirá el día que empiece a morder, que es estrictamente mejor que dejarlo sólo escrito.
_VARIABLE_DE_LA_BASE = "MRS_TEST_POSTGRES_URL"


def _la_lee_de_verdad(ruta: pathlib.Path) -> tuple:
    """Los sitios de un archivo donde la variable se USA, separados de donde sólo se NOMBRA.

    La distinción importa porque el ejecutor lee los bytes y no distingue: un archivo que la menciona en una
    docstring recibe una base que no necesita (un costo), y uno que la necesitara sin nombrarla no recibiría
    ninguna (una omisión por configuración, que es el defecto). Un nombre de variable de entorno es siempre un
    literal de texto, así que no sirve mirar tokens: se mira si el literal es el cuerpo de una docstring.
    """
    import ast

    texto = ruta.read_text(encoding="utf-8")
    if _VARIABLE_DE_LA_BASE not in texto:
        return ()
    arbol = ast.parse(texto)
    documentacion = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            primero = (nodo.body or [None])[0]
            if isinstance(primero, ast.Expr) and isinstance(primero.value, ast.Constant) \
                    and isinstance(primero.value.value, str):
                documentacion.add(id(primero.value))
    return tuple(nodo.lineno for nodo in ast.walk(arbol)
                 if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str)
                 and _VARIABLE_DE_LA_BASE in nodo.value and id(nodo) not in documentacion)


def test_i1_conftest_nombra_la_variable_solo_en_su_documentacion():
    """La medición que acota `TD-861`: el defecto es **latente**, no activo.

    Si `conftest.py` --que todo archivo hereda-- usara la variable en una fixture, cualquier archivo heredaría la
    necesidad de base sin nombrarla, el ejecutor no le daría ninguna, y la prueba se omitiría POR CONFIGURACIÓN con
    un motivo que no apunta a la causa. Hoy la única mención está en la **documentación** de
    `_no_machine_wide_streamlit_files`, que no pide ninguna base. El día que eso cambie, esta prueba se pone roja y
    la reparación de `TD-932` deja de ser aplazable.
    """
    conftest = pathlib.Path("conftest.py")
    assert conftest.is_file()
    assert _VARIABLE_DE_LA_BASE in conftest.read_text(encoding="utf-8"), "si dejara de nombrarla, revisar esta prueba"
    assert _la_lee_de_verdad(conftest) == (), (
        "conftest.py usa la variable fuera de su documentacion: la heuristica de bytes del ejecutor ya no basta")


def test_i1_control_la_medicion_distingue_usar_de_nombrar():
    """El contraste que la hace no vacua: en un archivo que SÍ la usa, la misma medición la encuentra."""
    quien = pathlib.Path("test_store_integrity_on_postgres.py")
    assert quien.is_file()
    assert _la_lee_de_verdad(quien), "el control positivo dejo de usar la variable: elegir otro archivo"


def test_i2_ningun_modulo_compartido_le_pasa_la_necesidad_de_base_a_otro():
    """La otra mitad: el único camino por el que un archivo heredaría la necesidad es un módulo compartido.

    Se mide sobre el árbol: cada archivo que usa la variable es un `test_*.py` --que el ejecutor ve por sus propios
    bytes-- y ninguno es un módulo auxiliar que otros importen. Es una **cota**, y se dice como tal: no prueba que
    preguntarle a pytest daría la misma partición, sólo que hoy no hay ninguna herencia que perder, que es
    exactamente lo que hacía falta medir antes de decidir si la reparación propia era urgente.
    """
    usan = [p.name for p in sorted(pathlib.Path(".").glob("*.py")) if _la_lee_de_verdad(p)]
    assert usan, "nadie usa la variable: revisar esta prueba antes que el ejecutor"
    no_son_pruebas = [n for n in usan if not n.startswith("test_")]
    assert no_son_pruebas == [], (no_son_pruebas, "un modulo auxiliar usa la variable y otros lo importan")
    ejecutor = pathlib.Path(".claude/skills/verificar-y-entregar/scripts/verificacion.py")
    assert _VARIABLE_DE_LA_BASE in ejecutor.read_text(encoding="utf-8"), "el ejecutor dejo de leer los bytes"


# == J · el censo de lectores entra al proceso obligatorio (`TD-850`, `TD-864`, `TD-916`) ========================
#: Las rutas con las que se mide el sexto bloque en las DOS direcciones. Cada una es real y está en el árbol: a la
#: izquierda, lo que debe pedirlo, con la razón por la que tocarla mueve uno de los siete eslabones; a la derecha,
#: lo que **no** debe pedirlo, que es lo que impide que la regla sea «pídelo siempre».
LO_PIDE = (
    ("candidate_lab/session.py", "es el consumidor: pide los lectores por nombre a la sombra"),
    ("candidate_lab/ui.py", "es la pantalla donde el valor tiene que aparecer"),
    ("runtime_shadow.py", "publica los testigos que el consumidor pide por nombre"),
    ("runtime_shadow_families.py", "declara la frontera del punto del adaptador"),
    ("runtime_tone_support.py", "es el escritor de norepinefrina"),
    ("runtime_authority_pair.py", "es la autoridad por minuto que la septima comprobacion mide"),
    ("runtime_pressure_snapshot.py", "es la instantanea que esa autoridad ejecuta"),
    ("clinical_trace_view.py", "dibuja el registro determinista en dos pantallas reales"),
    ("clinical_trace_store.py", "es el escritor del registro determinista"),
)
NO_LO_PIDE = (
    ("docs/PHASE14_REAL_SESSION_INTEGRATION.md", "un documento de prosa que ningun generador produce"),
    ("docs/REGISTRO_DEUDA_TECNICA.md", "un registro que un generador lee, pero que no mueve ningun lector"),
    ("test_real_session_integration.py", "la guarda misma: correrla es el bloque, no lo que lo pide"),
    ("app.py", "la aplicacion: alcanza la pagina del laboratorio y no declara ningun lector"),
    ("clinical_core/derived.py", "el nucleo comun, que ningun lector del laboratorio declara"),
    ("faculty_review_kit/region_conjunta_v1/README.md", "material de revision, fuera del arbol ejecutable"),
)


@pytest.mark.parametrize("ruta,por_que", LO_PIDE, ids=[r for r, _ in LO_PIDE])
def test_j1_un_diff_que_toca_un_lector_pide_el_bloque_de_lectores(ruta, por_que):
    """La dirección que muerde: el mandato pide ejecutar el censo «cuando una modificación pueda afectarlo»."""
    assert pathlib.Path(ruta).is_file(), ruta
    pedidos = vb.bloques_para((ruta,))
    assert vb.BLOQUE_LECTORES in pedidos, (ruta, por_que, sorted(pedidos))
    assert any(vb.RAZON_LECTOR in r or vb.RAZON_PANTALLA_DEL_REGISTRO in r for r in pedidos[vb.BLOQUE_LECTORES]), \
        pedidos[vb.BLOQUE_LECTORES]


@pytest.mark.parametrize("ruta,por_que", NO_LO_PIDE, ids=[r for r, _ in NO_LO_PIDE])
def test_j2_un_diff_que_no_toca_ningun_lector_no_lo_pide(ruta, por_que):
    """La dirección que NO muerde, que es la que impide que el bloque sea gratis de pedir y caro de correr."""
    assert pathlib.Path(ruta).exists(), ruta
    assert vb.BLOQUE_LECTORES not in vb.bloques_para((ruta,)), (ruta, por_que)


def test_j3_el_bloque_de_lectores_corre_todas_las_comprobaciones_y_el_arnes_por_caso():
    """Y lo que corre es lo que mide: la primitiva de las comprobaciones, y el arnés del que se generalizó.

    *[`TD-2500`, 2026-12-31: esta guarda fijaba la CIFRA siete, y el 2026-12-31 a las 16:03 otra línea añadió la
    **octava** comprobación que el apartado 26 del mandato pide («demostrar que el mecanismo heredado correspondiente
    dejó de gobernar el dominio transferido»), con su sucesión declarada y sin borrar las siete. La guarda se puso roja
    por un crecimiento que el mandato ordenó. QUÉ PROTEGÍA ANTES: que las comprobaciones fueran siete y que cada una
    tuviera su verificador. QUÉ PROTEGE AHORA: que **cada** comprobación declarada tenga su verificador y ninguna
    sobre --la mitad que de verdad importa, porque es la que impide que el bloque prometa algo que no corre-- y que
    las siete del mandato anterior sigan siendo **el prefijo** de la lista, que es lo que una sucesión declarada
    significa. Una comprobación nueva sin verificador, o un verificador sin comprobación, o reordenar las siete, la
    siguen poniendo roja; fijar la cifra no añadía nada que esto no diga.]*
    """
    assert vb.CONTENIDO[vb.BLOQUE_LECTORES] == ("test_real_session_integration.py",
                                                "test_candidate_lab_witness_reach.py")
    import test_real_session_integration_analysis as rsi
    assert set(rsi.CHECKERS) == set(rsi.COMPROBACIONES)
    assert rsi.COMPROBACIONES[:7] == rsi.COMPROBACIONES_DE_LAS_SIETE
    assert len(rsi.COMPROBACIONES) >= len(rsi.COMPROBACIONES_DE_LAS_SIETE) == 7
    assert len(set(rsi.COMPROBACIONES)) == len(rsi.COMPROBACIONES), rsi.COMPROBACIONES
    ordenes = vb.ordenes(("runtime_shadow.py",))
    assert any("test_real_session_integration.py" in o for o in ordenes), ordenes


def test_j4_una_ruta_que_no_se_sabe_clasificar_tambien_pide_el_censo_de_lectores():
    """Fallar cerrado incluye el bloque nuevo: si no se puede demostrar que no mueve un lector, se corre."""
    pedidos = vb.bloques_para(("algun/sitio/raro.conf",))
    assert vb.BLOQUE_LECTORES in pedidos
    assert any(vb.RAZON_DESCONOCIDA in r for r in pedidos[vb.BLOQUE_LECTORES])


def test_j5_el_selector_ya_conoce_candidate_lab_y_nombrarlo_no_redujo_lo_que_pide():
    """`TD-916`, cerrado en la dirección segura: se le da su razón **sin** dejar de pedir nada.

    Las dos mitades, medidas: `candidate_lab/` es ahora uno de los paquetes de sólo desarrollo que el selector
    nombra --así que el bloque de aislamiento se pide **por su razón** y no por desconocimiento-- y el conjunto de
    bloques que una ruta suya pide sigue siendo **todos**, porque no se ha medido cuál podría dejar de correr.
    """
    assert "candidate_lab/" in vb.PAQUETES_DE_SOLO_DESARROLLO
    pedidos = vb.bloques_para(("candidate_lab/session.py",))
    assert set(pedidos) == set(vb.BLOQUES), sorted(pedidos)
    razones = pedidos[vb.BLOQUE_AISLAMIENTO]
    assert any(vb.RAZON_AISLAMIENTO in r for r in razones), razones
    assert any(vb.RAZON_LECTOR in r for r in pedidos[vb.BLOQUE_LECTORES])


def test_j6_las_rutas_de_lectores_declaradas_existen_y_ninguna_sobra():
    """Una declaración que el árbol ya no tiene es una regla muerta, y aquí se mide en las dos direcciones."""
    for entrada in vb.RUTAS_DE_LECTORES:
        destino = pathlib.Path(entrada.rstrip("/"))
        assert destino.exists(), entrada
    for ruta in vb.RUTAS_DEL_REGISTRO:
        assert pathlib.Path(ruta).is_file(), ruta
    # y cada una pide el bloque: una entrada que no lo pidiera seria una regla que no hace nada
    for entrada in vb.RUTAS_DE_LECTORES + vb.RUTAS_DEL_REGISTRO:
        muestra = entrada + "session.py" if entrada.endswith("/") else entrada
        assert vb.BLOQUE_LECTORES in vb.bloques_para((muestra,)), entrada


# == K · lo que la cadena de `continue` dejaba salir sin pedir nada (`TD-1951`, `TD-1952`) ========================
#: Los nombres largos van en constantes, no como literal dentro de un `in`: este archivo nombra módulos de la
#: aplicación, así que un literal de ocho caracteres o más dentro de una comparación `in` crearía una fijación de
#: texto y movería el documento del coste de integración. Es el mismo mecanismo que esta serie mide (`TD-1953`).
ARNES_QUE_FIJA = "test_transitional_retirement_analysis.py"
DOCUMENTO_SIN_GENERADOR = "docs/PHASE4_PRESSURE_ROUTING.md"
GUARDA_DE_LA_CIFRA = "test_phase4_pressure_view.py"


def test_k1_un_arnes_que_fija_un_literal_pide_la_guarda_de_los_dos_documentos_que_mueve():
    """Las dos direcciones. Antes, cualquier `test_*` salía del selector sin pedir nada más que las regresiones."""
    pedidos = vb.bloques_para((ARNES_QUE_FIJA,), (ARNES_QUE_FIJA,))
    assert vb.dd.fija_literales(ARNES_QUE_FIJA)["fija"] is True
    for documento in vb.DOCUMENTOS_QUE_MUEVE_UNA_FIJACION:
        assert vb.GUARDA_DE[documento] in pedidos, (documento, pedidos)
    razones = [r for grupo in pedidos.values() for r in grupo]
    assert any(vb.RAZON_FIJACION in r for r in razones), razones
    # y ayer no lo pedía: el selector congelado no conoce la regla
    ayer = vb.bloques_para_anterior((ARNES_QUE_FIJA,), (ARNES_QUE_FIJA,))
    assert set(pedidos) - set(ayer), (sorted(pedidos), sorted(ayer))


def test_k1_control_un_arnes_que_NO_fija_nada_no_pide_el_bloque():
    """El contraste que hace no vacuo lo anterior: si lo pidiera cualquier `test_*`, no distinguiría nada."""
    inventado = "test_un_arnes_que_no_existe.py"
    assert vb.dd.fija_literales(inventado)["fija"] is False
    pedidos = vb.bloques_para((inventado,), (inventado,))
    assert set(pedidos) == {vb.BLOQUE_REGRESIONES}, pedidos


def test_k2_los_dos_documentos_que_mueve_una_fijacion_estan_medidos_y_son_los_que_leen_fijaciones():
    medido = vb.dd.FIJACION_MEDIDA
    assert vb.DOCUMENTOS_QUE_MUEVE_UNA_FIJACION == tuple(sorted(medido["un_arnes_que_fija_un_literal_mueve"]))
    assert len(vb.DOCUMENTOS_QUE_MUEVE_UNA_FIJACION) == 2, vb.DOCUMENTOS_QUE_MUEVE_UNA_FIJACION
    assert medido["de_cuantos"] == 18 and medido["medido_el"] and medido["como"] and medido["cuidado"]
    # y cada uno es un documento generado real, con su guarda en un bloque
    for documento in vb.DOCUMENTOS_QUE_MUEVE_UNA_FIJACION:
        assert documento in vb.dd.GENERADOS and vb.GUARDA_DE[documento] in vb.BLOQUES
    # la sonda trivial sigue midiendo cero, y ahora sobre los dieciocho: las dos sondas miden cosas distintas
    assert vb.dd.CRECIMIENTO_MEDIDO["un_modulo_test_nuevo_mueve_de_los_dieciocho"] == ()


def test_k3_un_documento_sin_generador_pide_la_guarda_donde_su_cifra_esta_escrita():
    pedidos = vb.bloques_para((DOCUMENTO_SIN_GENERADOR,), ())
    assert vb.BLOQUE_DOCUMENTOS in pedidos, pedidos
    razones = [r for grupo in pedidos.values() for r in grupo]
    assert any(vb.RAZON_CIFRA_EN_UNA_PRUEBA in r for r in razones), razones
    # y el archivo donde la cifra vive también lo pide, porque tocarlo mueve la otra mitad de la comparación
    assert vb.BLOQUE_DOCUMENTOS in vb.bloques_para((GUARDA_DE_LA_CIFRA,), ())
    # ayer, una ruta de `docs/` que no fuera un documento generado salía por `continue`
    assert vb.BLOQUE_DOCUMENTOS not in vb.bloques_para_anterior((DOCUMENTO_SIN_GENERADOR,), ())


def test_k3_control_otro_documento_de_docs_que_no_publica_ninguna_cifra_rederivada_no_lo_pide():
    assert vb.BLOQUE_DOCUMENTOS not in vb.bloques_para(("docs/PHASE3_SHARED_COORDINATES.md",), ())


def test_k4_la_guarda_de_la_cifra_esta_en_el_contenido_del_bloque_y_el_archivo_existe():
    """`TD-866` pedía que ninguna guarda byte a byte quedara fuera de un bloque. Ésta no se descubre por AST."""
    assert GUARDA_DE_LA_CIFRA in vb.CONTENIDO[vb.BLOQUE_DOCUMENTOS], vb.CONTENIDO[vb.BLOQUE_DOCUMENTOS]
    assert pathlib.Path(GUARDA_DE_LA_CIFRA).is_file()
    for documento, dato in vb.dd.MEDIDOS_EN_UNA_PRUEBA.items():
        assert pathlib.Path(documento).is_file(), documento
        assert dato["fijada_en"].split("::")[0] in vb.CONTENIDO[vb.BLOQUE_DOCUMENTOS], dato
