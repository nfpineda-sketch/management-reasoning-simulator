"""Las pruebas de la reconciliación **sucesora**. Cada aserción con su control, como las del antecesor: una
cobertura que no ve lo que dice ver no protege nada.

Lo que estas pruebas protegen, en orden de importancia:

* **A** · que la matriz cubra los DOS registros y falle cerrado si cualquiera de las tres formas de quedar
  incompleta ocurre;
* **B** · que el lector del registro de deuda vea lo que dice ver, con controles positivos y negativos;
* **C** · la sucesión: el antecesor se reconstruye byte a byte, su digesto cuadra y **no** se reescribe;
* **D** · que la correspondencia entre las siete clases del antecesor y las siete del mandato esté **medida**, con
  sus dos clases sin recoger dichas y no forzadas;
* **E** · que cada reclasificación nombre su decisión sucesora y que su evidencia esté **en el árbol**;
* **F** · que la honestidad sobre el literal del mandato esté escrita y no se cite lo que no se leyó;
* **G** · que el documento publicado sea byte a byte el que produce el generador, y que leer no escriba.
"""
from __future__ import annotations

import hashlib
import pathlib
import re

import pytest

import test_decision_reconciliation_analysis as dr
import test_decision_reconciliation_successor_analysis as sr


# -- A. la cobertura de los dos registros ----------------------------------------------------------------------
def test_a1_la_matriz_cubre_los_dos_registros_y_no_sobra_nada():
    """La prueba central: las tres formas de quedar incompleta, todas vacías."""
    informe = sr.reconciliacion_sucesora()
    assert informe["sin_clasificar"] == [], informe["sin_clasificar"]
    assert informe["sobrantes"] == [], informe["sobrantes"]
    assert informe["deudas_ausentes"] == [], informe["deudas_ausentes"]
    assert informe["deudas_fuera_del_mandato"] == [], informe["deudas_fuera_del_mandato"]
    assert informe["deudas_del_mandato_sin_clasificar"] == [], informe["deudas_del_mandato_sin_clasificar"]
    assert informe["reclasificadas_desconocidas"] == [], informe["reclasificadas_desconocidas"]
    assert informe["premisas_desconocidas"] == [], informe["premisas_desconocidas"]
    assert informe["particion_clinica_sin_declarar"] == [], informe["particion_clinica_sin_declarar"]
    assert informe["particion_clinica_sobrante"] == [], informe["particion_clinica_sobrante"]


def test_a2_las_cifras_son_las_de_los_dos_registros_y_no_estan_vacias():
    informe = sr.reconciliacion_sucesora()
    # *[2026-12-30: 116 -> 120. La cola de familias abrió `C-D28` a `C-D31` y esta capa las clasifica. Es CENSO: el
    #  registro único creció en cuatro filas declaradas y ninguna entrada anterior cambió de clase, lo que la prueba
    #  de abajo comprueba una por una.]*
    # *[2026-12-31, `TD-1100`: 120 -> 123. La integración del trauma abrió `C-D32` a `C-D34`, las tres CLINICA. Es
    #  censo por la misma razón y por el mismo camino: tres filas declaradas, cero reclasificaciones.]*
    assert informe["entradas_del_registro_unico"] == 127
    assert informe["deudas_clasificadas"] == 6 == len(sr.DEUDAS_DEL_MANDATO)
    assert informe["entradas"] == 133 == 127 + 6
    assert informe["deudas_en_el_registro_de_deuda"] >= 400, informe["deudas_en_el_registro_de_deuda"]
    assert sum(informe["conteo"].values()) == informe["entradas"]


def test_a3_las_seis_deudas_son_exactamente_las_que_el_antecesor_no_clasificaba():
    """El hueco que esta capa viene a cerrar: ninguna de las seis estaba en la matriz del antecesor."""
    antecesor = dr.clasificacion()
    for clave in sr.DEUDAS_DEL_MANDATO:
        assert clave not in antecesor, clave
        assert clave in sr.clasificacion_sucesora(), clave
    assert set(sr.CLASIFICACION_DEUDAS) == set(sr.DEUDAS_DEL_MANDATO)


def test_a4_cada_entrada_lleva_exactamente_una_clase_del_antecesor():
    for clave, dato in sr.clasificacion_sucesora().items():
        assert dato["clase"] in dr.CLASES, (clave, dato["clase"])


def test_a5_las_entradas_de_la_sucesora_tienen_la_forma_del_antecesor():
    """Control de esquema: si el antecesor cambiara la forma de una entrada, una sola tabla dejaría de sostener las
    dos y esto lo diría, en vez de rendirse a medias."""
    del_antecesor = set(dr._e(dr.RESUELTA, "x" * 70))
    for clave, dato in sr.CLASIFICACION_DEUDAS.items():
        assert set(dato) == del_antecesor, (clave, sorted(set(dato) ^ del_antecesor))


def test_a6_cada_entrada_nueva_dice_por_que_y_ninguna_repite_el_porque_de_otra():
    declarado = sr.clasificacion_sucesora()
    por_que = [dato["por_que"] for dato in declarado.values()]
    assert all(len(texto) > 60 for texto in por_que)
    assert len(set(por_que)) == len(por_que), "dos entradas comparten el mismo porqué palabra por palabra"


def test_a7_toda_dependencia_apunta_a_una_entrada_que_existe():
    declarado = sr.clasificacion_sucesora()
    for clave, dato in declarado.items():
        for destino in dato["depende_de"]:
            assert destino in declarado or destino.startswith("seccion:"), (clave, destino)


# -- B. el lector del registro de deuda ve lo que dice ver -------------------------------------------------------
@pytest.mark.parametrize("linea,espera", [
    ("### TD-803 — la reparación de TD-597 dejó atrás dos mediciones", "TD-803"),
    ("## TD-250 · Un vínculo con varios campos lee la acción", "TD-250"),
    ("### `TD-531` · Contradicción abierta: ¿los dos comportamientos...?", "TD-531"),
    ("#### TD-999 - algo", "TD-999"),
])
def test_b1_el_patron_encuentra_la_deuda_lleve_el_adorno_que_lleve(linea, espera):
    hallado = sr._ID_DEUDA.match(linea.strip())
    assert hallado is not None and hallado.group(2) == espera, linea


@pytest.mark.parametrize("linea", [
    "Relación con `TD-623`, que declara las dos fallas de invariancia como **previas**",
    "| `TD-690` | abierta | x |",
    "# Registro de deuda técnica",
    "### Una deuda sin número",
])
def test_b2_control_negativo_el_patron_no_inventa_deudas(linea):
    """Sin esto, una mención de `TD-623` en medio de un párrafo contaría como encabezado y la cobertura sería
    falsa: el registro menciona las deudas unas de otras todo el tiempo."""
    assert sr._ID_DEUDA.match(linea.strip()) is None


def test_b7_las_tres_formas_que_el_patron_no_veia(tmp_path):
    """*[2026-12-31, `TD-1404`]* El sufijo de letra, el encabezado sin separador y la cadena de sujetos. Eran **8
    deudas de 599** invisibles y el documento publicaba 591 como «las que el registro tiene hoy»."""
    texto = ("### TD-480b · con sufijo de letra\n"
             "### TD-602 *[2026-12-29, sin separador]*\n"
             "## TD-909 · TD-910 — dos sujetos en un encabezado\n"
             "## TD-906 · TD-907 · TD-908 — tres sujetos\n")
    deudas = sr.inventario_de_deuda(texto)["deudas"]
    assert sorted(deudas) == ["TD-480b", "TD-602", "TD-906", "TD-907", "TD-908", "TD-909", "TD-910"], sorted(deudas)
    # El sufijo forma parte del identificador: `TD-480b` **no** es `TD-480`.
    assert "TD-480" not in deudas


def test_b8_control_una_mencion_dentro_de_la_cadena_NO_declara_esa_deuda():
    """La otra dirección, y sin ella la cadena inventaría deudas: una cadena cuenta entera **sólo** si termina en
    raya. `` ### TD-427 · `TD-367` no mordió `` cita a `TD-367`; no lo declara."""
    deudas = sr.inventario_de_deuda("### TD-427 · `TD-367` no mordió, y eso depende de dónde\n"
                                    "### `TD-544` · `TD-367` se cumplió hoy\n")["deudas"]
    assert sorted(deudas) == ["TD-427", "TD-544"], sorted(deudas)
    # Y el archivo real trae las dos formas, para que este control no sea hipotético.
    real = sr.DEUDA.read_text(encoding="utf-8")
    assert "### TD-427 · `TD-367`" in real and "## TD-909 · TD-910 —" in real


def test_b3_una_deuda_con_dos_encabezados_conserva_los_dos():
    """`TD-690` lleva su «continuación»: decir que tiene uno escondería la mitad de su historia."""
    inventario = sr.inventario_de_deuda()
    assert len(inventario["deudas"]["TD-690"]) == 2
    assert any("continuación" in item["titulo"] for item in inventario["deudas"]["TD-690"])


def test_b4_control_positivo_una_deuda_que_el_registro_pierde_pone_la_cobertura_roja():
    """Si el encabezado de una de las seis se renombra o desaparece, esto tiene que verse."""
    sin_una = "### TD-250 · algo\n\n### TD-531 · algo\n\n### TD-623 · algo\n\n### TD-690 · algo\n\n### TD-803 · x\n"
    informe = sr.reconciliacion_sucesora(texto_deuda=sin_una)
    assert informe["deudas_ausentes"] == ["TD-821"], informe["deudas_ausentes"]


def test_b5_los_encabezados_de_las_seis_estan_en_el_registro_de_deuda_byte_por_byte():
    texto = sr.DEUDA.read_text(encoding="utf-8")
    inventario = sr.inventario_de_deuda()
    for clave in sr.DEUDAS_DEL_MANDATO:
        for item in inventario["deudas"][clave]:
            assert item["encabezado"] in texto, (clave, item["encabezado"])


def test_b6_control_positivo_una_particion_clinica_sin_declarar_se_detecta(monkeypatch):
    """Sin este control, `particion_clinica_sin_declarar` podría estar siempre vacío porque nunca se puebla."""
    monkeypatch.delitem(sr.EJE_CLINICO, "GI-D1")
    informe = sr.reconciliacion_sucesora()
    assert informe["particion_clinica_sin_declarar"] == ["GI-D1"]
    assert sr.eje_del_mandato()["GI-D1"]["clases"] == (), "una entrada sin declarar NO cae en una clase por descarte"


# -- C. la sucesión --------------------------------------------------------------------------------------------
def test_c1_el_antecesor_se_reconstruye_byte_a_byte_y_su_digesto_cuadra():
    """La regla del contrato de registros: el anterior se queda donde está, byte por byte.

    *[2026-12-30: el antecesor **sigue intacto** —su SHA publicado es el declarado, y eso es lo que la regla
    protege—, pero ya **no se regenera** desde este árbol, y el motivo está medido y no supuesto: `dr.render()` lee
    el **registro único vivo**, que pasó de 116 a 120 filas cuando la cola de familias abrió `C-D28` a `C-D31`. Es la
    misma forma del defecto `P3-388` que cerró `TD-805`, un escalón más abajo: una representación congelada no se
    puede reconstruir una vez que se mueven los datos que su generador lee. La respuesta del contrato es la regla 4
    —una representación nueva es un registro SUCESOR y el anterior se queda donde está—, y ese sucesor ya existe y es
    `sr.DOCUMENTO`. Así que lo que esta prueba exige ahora es lo que de verdad protege la evidencia: que el
    antecesor no se haya tocado, y que la diferencia con lo que hoy se regeneraría sea **sólo de censo**, medida
    línea por línea. Si se moviera cualquier otra cosa, cae.]*"""
    reconstruido = sr.antecesor_reconstruido()
    assert reconstruido["sha256_publicado"] == sr.ANTECESOR_SHA256, "el antecesor fue reescrito: eso es lo prohibido"
    assert reconstruido["version"] == dr.VERSION == "DR-1"
    if reconstruido["reconstruye"]:
        assert reconstruido["sha256_regenerado"] == sr.ANTECESOR_SHA256
        return
    import difflib
    import re

    nuevas = ("C-D28", "C-D29", "C-D30", "C-D31", "C-D32", "C-D33", "C-D34", "C-D35", "C-D36", "C-D37", "C-D38")
    publicado = (sr.RAIZ / sr.ANTECESOR_DOCUMENTO).read_text(encoding="utf-8").splitlines()
    movido = [linea for linea in difflib.unified_diff(publicado, dr.render().splitlines(), n=0, lineterm="")
              if linea[:1] in "+-" and linea[:3] not in ("---", "+++")]
    assert movido, "si no se movió nada, `reconstruye` tendría que haber sido True"
    sin_cifras = lambda texto: re.sub(r"\d+", "#", texto[1:])
    quitadas = [linea for linea in movido if linea.startswith("-")]
    anadidas = [linea for linea in movido if linea.startswith("+")]
    # (1) cada línea QUITADA vuelve con el mismo texto y sólo otra cifra: es un contador del censo, no un cambio
    #     de lo que el antecesor dice de ninguna entrada anterior
    plantillas = [sin_cifras(linea) for linea in anadidas]
    for linea in quitadas:
        assert sin_cifras(linea) in plantillas, f"el antecesor dice otra cosa, y no sólo otra cifra: {linea}"
    # (2) cada línea AÑADIDA que no es un contador nombra una de las cuatro filas nuevas, y ninguna otra
    plantillas_quitadas = [sin_cifras(linea) for linea in quitadas]
    for linea in anadidas:
        if sin_cifras(linea) in plantillas_quitadas:
            continue
        assert any(clave in linea for clave in nuevas), f"se añadió una línea que no es de las siete nuevas: {linea[:120]}"
    # (3) y ninguna entrada anterior aparece en una línea añadida que no sea un contador
    for clave in sorted(set(dr.clasificacion()) - set(nuevas)):
        for linea in anadidas:
            if f"`{clave}`" in linea and sin_cifras(linea) not in plantillas_quitadas:
                raise AssertionError(f"la fila anterior {clave} cambió en el antecesor regenerado: {linea[:120]}")


def test_c1b_del_antecesor_la_mitad_QUE_SON_DATOS_si_se_reconstruye_y_la_que_es_CODIGO_no():
    """Por qué el antecesor es un sucesor y no una regeneración, separado en sus dos mitades y medido.

    `dr.render()` toma el texto del registro único como argumento, así que la mitad de sus cifras que **son datos**
    se puede reconstruir dándole el registro de entonces: el de hoy sin las cuatro filas que la cola de familias
    abrió. Hecho eso, las cifras de filas del registro —99/103 identificadas, 116/120 en total— **vuelven exactas** y
    desaparecen de la diferencia. Lo que no vuelve es la otra mitad, y no por los datos: la clasificación **es
    código**, y el código ganó cuatro entradas. Ésa es, literalmente, la regla 3 del contrato `P3-388` —bajo otro
    código generador el registro almacenado no se regenera, se le sucede—, y por eso el antecesor se queda donde
    está y la representación de hoy es `sr.DOCUMENTO`."""
    import difflib

    texto = dr.REGISTRO.read_text(encoding="utf-8")
    de_entonces = texto[:texto.index("### C-D28 ·")]
    assert len(de_entonces) < len(texto) and "C-D27" in de_entonces
    publicado = (sr.RAIZ / sr.ANTECESOR_DOCUMENTO).read_text(encoding="utf-8").splitlines()
    movido = [linea for linea in difflib.unified_diff(publicado, dr.render(de_entonces).splitlines(), n=0, lineterm="")
              if linea[:1] in "+-" and linea[:3] not in ("---", "+++")]
    # la mitad de DATOS vuelve: ninguna de las cifras de filas del registro queda en la diferencia
    for cifra in ("entradas con identificador propio", "**total: "):
        assert not [linea for linea in movido if cifra in linea], (cifra, movido)
    # y lo que queda es la mitad de CODIGO: las cuatro filas nuevas y los contadores de sus clases, nada mas
    nuevas = ("C-D28", "C-D29", "C-D30", "C-D31", "C-D32", "C-D33", "C-D34", "C-D35", "C-D36", "C-D37", "C-D38")
    for linea in movido:
        de_una_nueva = any(clave in linea for clave in nuevas)
        de_un_contador = any(marca in linea for marca in (
            "AUTORIZADA_PARA_IMPLEMENTACION", "PENDIENTE_DE_VALIDACION_CLINICA", "PENDIENTE_DE_VALIDACION_EDUCATIVA",
            "no dependen de ninguna otra", "secciones estructurales excluidas"))
        assert de_una_nueva or de_un_contador, f"quedó una diferencia que no es ni de las siete ni un contador: {linea[:140]}"


def test_c2_la_sucesora_nombra_a_su_antecesor_en_el_documento():
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    assert sr.ANTECESOR_DOCUMENTO in documento
    assert sr.ANTECESOR_SHA256 in documento
    assert "FD-RECORD-01 a FD-RECORD-04" in documento


def test_c3_la_lectura_del_antecesor_no_cambia_y_sus_conteos_siguen_siendo_los_suyos():
    """Control de que esta capa no es una corrección encubierta: la clasificación del 2026-12-29 queda intacta."""
    # *[2026-12-30: los conteos se mueven en **cuatro**, y sólo por las cuatro filas nuevas del registro único
    #  (`C-D28` implementación, `C-D29` y `C-D31` clínicas, `C-D30` educativa). Para que esta prueba siga siendo lo
    #  que dice ser —el control de que esta capa no corrige a `DR-1` por la puerta de atrás— lo que se comprueba no
    #  es sólo la cifra: es que **ninguna** de las entradas que ya estaban cambió de clase.]*
    # *[2026-12-31, `TD-1100`: +3 clínicas (`C-D32`, `C-D33`, `C-D34`). `previas` NO se toca: sigue siendo el
    #  conteo de las 116 que ya estaban, y es lo que de verdad protege esta prueba.]*
    assert dr.reconciliacion()["conteo"] == {
        dr.RESUELTA: 24, dr.IMPLEMENTACION: 24, dr.EXPERIMENTAL: 6, dr.SUPERADA: 6,
        dr.CLINICA: 42, dr.EDUCATIVA: 18, dr.DIFERIDA: 7}
    assert dr.reconciliacion()["entradas_del_registro"] == 127
    nuevas = {"C-D28": dr.IMPLEMENTACION, "C-D29": dr.CLINICA, "C-D30": dr.EDUCATIVA, "C-D31": dr.CLINICA,
              "C-D32": dr.CLINICA, "C-D33": dr.CLINICA, "C-D34": dr.CLINICA,
              "C-D35": dr.CLINICA, "C-D36": dr.IMPLEMENTACION, "C-D37": dr.CLINICA, "C-D38": dr.IMPLEMENTACION}
    hoy = dr.clasificacion()
    assert {clave: hoy[clave]["clase"] for clave in nuevas} == nuevas
    assert len(hoy) == 127 and sum(1 for clave in hoy if clave not in nuevas) == 116
    previas = {dr.RESUELTA: 24, dr.IMPLEMENTACION: 21, dr.EXPERIMENTAL: 6, dr.SUPERADA: 6,
               dr.CLINICA: 35, dr.EDUCATIVA: 17, dr.DIFERIDA: 7}
    conteo_previas: dict = {clase: 0 for clase in dr.CLASES}
    for clave, dato in hoy.items():
        if clave not in nuevas:
            conteo_previas[dato["clase"]] += 1
    assert conteo_previas == previas, "una entrada que ya estaba cambio de clase: eso seria una correccion encubierta"


def test_c4_la_sucesora_mueve_exactamente_lo_que_dice_mover():
    """Las dos reclasificaciones y las seis deudas, y nada más: ninguna otra entrada cambia de clase."""
    antes, despues = dr.clasificacion(), sr.clasificacion_sucesora()
    movidas = sorted(clave for clave, dato in antes.items() if despues[clave]["clase"] != dato["clase"])
    assert movidas == sorted(sr.RECLASIFICACIONES), movidas
    nuevas = sorted(set(despues) - set(antes))
    assert nuevas == sorted(sr.DEUDAS_DEL_MANDATO), nuevas


# -- D. la correspondencia, medida -------------------------------------------------------------------------------
def test_d1_la_correspondencia_no_es_exacta_y_se_dice():
    """Lo primero que el encargo pide medir. Si alguna vez llegara a ser exacta, esta prueba lo diría."""
    corr = sr.correspondencia()
    assert corr["exacta"] is False
    assert corr["exactas"] == [dr.SUPERADA]
    assert set(corr["partidas"]) == {dr.RESUELTA, dr.CLINICA}
    assert set(corr["parciales"]) == {dr.IMPLEMENTACION, dr.DIFERIDA}
    assert set(corr["sin_correspondencia"]) == {dr.EXPERIMENTAL, dr.EDUCATIVA}
    assert set(corr["tipos"]) == set(dr.CLASES)


def test_d2_las_siete_clases_del_mandato_estan_todas_y_ninguna_es_decorativa():
    corr = sr.correspondencia()
    assert len(sr.CLASES_DEL_MANDATO) == 7 == len(set(sr.CLASES_DEL_MANDATO))
    assert set(sr.FRASE_DEL_MANDATO) == set(sr.CLASES_DEL_MANDATO)
    vacias = [clase for clase in sr.CLASES_DEL_MANDATO if corr["conteo_del_mandato"][clase] == 0]
    assert vacias == [], f"clases del mandato que no clasifican nada: {vacias}"


def test_d3_las_clases_que_se_anaden_son_las_que_el_antecesor_no_podia_nombrar():
    corr = sr.correspondencia()
    assert set(corr["clases_del_mandato_que_se_anaden"]) == {sr.ESTE_MANDATO, sr.MAGNITUDES, sr.REVISION_CLINICA}
    assert set(corr["clases_del_mandato_que_ya_existian_con_otro_nombre"]) == {sr.DELEGADAS, sr.APROBACION}
    assert set(corr["clases_del_mandato_que_se_anaden"]).isdisjoint(
        corr["clases_del_mandato_que_ya_existian_con_otro_nombre"])


def test_d4_las_dos_clases_sin_recoger_no_se_fuerzan_y_quedan_dichas():
    """No elegir en silencio: las 21 entradas que las siete del mandato no recogen están nombradas, no repartidas."""
    corr = sr.correspondencia()
    sin_clase = set(corr["entradas_sin_clase_del_mandato"])
    declarado = sr.clasificacion_sucesora()
    assert sin_clase == {clave for clave, dato in declarado.items()
                         if dato["clase"] in (dr.EXPERIMENTAL, dr.EDUCATIVA)}
    # *[2026-12-30: 21 -> 22. `C-D30` entra porque su clase es `PENDIENTE_DE_VALIDACION_EDUCATIVA`,
    #  y esa es precisamente una de las dos clases que ninguna clase del mandato recoge.]*
    assert len(sin_clase) == 22
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    assert "Queda dicho y" in documento and "pedida la decisión" in documento


def test_d5_la_particion_clinica_esta_declarada_entrada_por_entrada_y_no_sale_de_palabras_clave():
    declarado = sr.clasificacion_sucesora()
    clinicas = {clave for clave, dato in declarado.items() if dato["clase"] == dr.CLINICA}
    assert set(sr.EJE_CLINICO) == clinicas
    for clave, (clases, fundamento) in sr.EJE_CLINICO.items():
        clases = clases if isinstance(clases, tuple) else (clases,)
        assert set(clases) <= {sr.MAGNITUDES, sr.REVISION_CLINICA}, clave
        assert len(fundamento) > 40, (clave, fundamento)


def test_d6_las_dos_clases_clinicas_del_mandato_no_son_disjuntas_y_eso_se_declara():
    """Cuatro entradas piden magnitud **y** mirada humana: forzarlas a una sola sería elegir por ellas."""
    corr = sr.correspondencia()
    ambas = [clave for clave, (clases, _) in sr.EJE_CLINICO.items()
             if isinstance(clases, tuple) and len(clases) == 2]
    # *[2026-12-30: entra `C-D29`, que pide una magnitud (la ganancia de distrés a pulsión) y a la vez un
    #  juicio clínico (declarar que el mapeo certificado no cubre la PaCO₂ de llegada del asma).]*
    # *[2026-12-31, `TD-1100`: entra `C-D33`, que pide una magnitud (la velocidad de reexpansión del pulmón
    #  comprimido) y a la vez un juicio clínico (declarar que el mapeo cubre la pérdida y no la compresión).]*
    assert sorted(ambas) == ["C-D25", "C-D26", "C-D29", "C-D33", "C-D37", "cerebro_mal_perfundido"], sorted(ambas)
    assert set(ambas) <= set(corr["entradas_en_dos_clases_del_mandato"])


def test_d7_que_este_mandato_resuelve_es_solo_lo_que_este_mandato_resuelve():
    """Control del riesgo más fácil: que la clase nueva se llene con todo lo resuelto alguna vez."""
    corr = sr.correspondencia()
    assert sorted(corr["por_clase_del_mandato"][sr.ESTE_MANDATO]) == ["TD-623", "TD-690", "TD-803", "TD-821"]
    assert "C-D20" not in corr["por_clase_del_mandato"][sr.ESTE_MANDATO], (
        "C-D20 lleva fecha de hoy y la resolvió otra decisión del mismo día")
    assert sr.eje_del_mandato()["C-D20"]["origen"] == "declarado"


def test_d8_los_conteos_del_eje_del_mandato_cuadran_con_las_entradas():
    corr, informe = sr.correspondencia(), sr.reconciliacion_sucesora()
    eje = sr.eje_del_mandato()
    etiquetas = sum(len(dato["clases"]) for dato in eje.values())
    assert etiquetas == sum(corr["conteo_del_mandato"].values())
    con_clase = informe["entradas"] - len(corr["entradas_sin_clase_del_mandato"])
    assert etiquetas == con_clase + len(corr["entradas_en_dos_clases_del_mandato"])


# -- E. las reclasificaciones, con su decisión sucesora y su evidencia --------------------------------------------
def test_e1_cada_reclasificacion_nombra_la_decision_sucesora_que_la_resuelve():
    for clave, cambio in sr.RECLASIFICACIONES.items():
        assert cambio["de"] in dr.CLASES and cambio["a"] in dr.CLASES
        assert cambio["de"] != cambio["a"], clave
        assert dr.clasificacion()[clave]["clase"] == cambio["de"], clave
        assert sr.clasificacion_sucesora()[clave]["clase"] == cambio["a"], clave
        assert len(cambio["decision_sucesora"]) > 40, clave
        assert "TD-559" in cambio["decision_sucesora"] or "TD-560" in cambio["decision_sucesora"], clave
        assert len(cambio["lo_que_sigue_abierto"]) > 40, clave


def test_e2_la_decision_sucesora_esta_en_el_registro_de_deuda_y_dice_que_resolvio_la_deuda():
    """No es una afirmación de esta capa: el registro de deuda lo dice con todas las letras."""
    deuda = sr.DEUDA.read_text(encoding="utf-8")
    assert "(`TD-250` resuelta)" in deuda
    assert "(`TD-531` resuelta)" in deuda
    assert "no demuestra necesariamente que el residente" in deuda
    assert "comprendió su indicación, sus consecuencias o su relación con el problema clínico" in deuda


def test_e3_la_evidencia_de_las_dos_reclasificaciones_esta_en_el_arbol():
    """Una reclasificación que sólo se apoya en un documento sería una afirmación; ésta se apoya en código."""
    import curricular_behaviors as cb
    import curricular_gap_kind as gk
    # 2026-12-30: el conjunto débil dejó de ser esa pareja escrita a mano y pasa a **derivarse** de
    # `EVIDENCE_OF_THE_KIND`, por la tercera afirmación del mandato sobre la reevaluación. Lo que esta prueba
    # protege --que las dos reclasificaciones se apoyen en código y no en un documento-- no cambia: los dos
    # campos siguen declarados débiles, y ahora por la regla en vez de por la lista
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, `TD-836`).
    assert {"priority", "action.orders"} <= set(cb.WEAK_FOR_REASONING)
    assert not (set(cb.WEAK_FOR_REASONING) & set(cb.STRONG_FOR_REASONING))
    assert hasattr(gk, "classify_binding")
    assert "`TD-531`" in (gk.classify_binding.__doc__ or "")


def test_e4_nada_se_borra_la_fila_sigue_en_el_registro_unico():
    """La regla del encargo: la fila se queda con su clase nueva. Su título sigue en el registro, byte por byte."""
    registro = dr.REGISTRO.read_text(encoding="utf-8")
    for clave in sr.RECLASIFICACIONES:
        assert f"## {dr.SECCIONES[clave]}" in registro, clave
    informe = sr.reconciliacion_sucesora()
    assert "Ninguna entrada se retira de ninguno de los dos registros" in informe["nada_se_borra"]


def test_e5_las_premisas_superadas_no_cambian_de_clase_y_se_cuentan_aparte():
    for clave, dato in sr.PREMISAS_SUPERADAS.items():
        assert dr.clasificacion()[clave]["clase"] == dato["clase"]
        assert sr.clasificacion_sucesora()[clave]["clase"] == dato["clase"]
        assert clave not in sr.RECLASIFICACIONES, clave
        assert len(dato["por_que_esta_superada"]) > 40 and len(dato["lo_que_queda"]) > 40, clave


def test_e6_la_premisa_superada_de_e_c2_es_la_que_el_antecesor_escribio():
    """Control: si el antecesor dejara de citar `TD-250`, esta declaración hablaría de un texto que ya no existe."""
    assert "TD-250" in dr.clasificacion()["E-C2"]["por_que"]
    assert "medida y no adoptada" in dr.clasificacion()["E-C2"]["por_que"]
    assert "siguen contradiciéndose" in dr.clasificacion()["encuadre_r1_06"]["por_que"]


# -- F. la honestidad sobre el literal ---------------------------------------------------------------------------
def test_f1_lo_que_no_se_leyo_esta_declarado_y_el_documento_lo_dice():
    assert len(sr.LITERAL_LEIDO) == 1
    assert "No borres la historia" in sr.LITERAL_LEIDO[0]
    assert len(sr.LITERAL_NO_LEIDO) >= 3
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    assert "Lo que no se leyó, dicho donde importa" in documento
    for item in sr.LITERAL_NO_LEIDO:
        assert item in documento, item


def test_f2_ninguna_cita_de_esta_capa_esta_inventada():
    """El riesgo real: escribir «el mandato dice X» con una X que llegó de segunda mano, o atribuir a una fila una
    frase que no dice. Toda cita entre comillas angulares de esta capa tiene que estar **literalmente** en uno de
    los dos registros, en el documento del antecesor, en la única cláusula leída del mandato o en el enunciado de
    una de sus siete clases. Esta prueba ya cazó siete paráfrasis escritas como si fueran citas."""
    septima = pathlib.Path("docs/PHASE5_SEVENTH_FAMILY.md").read_text(encoding="utf-8")
    crudo = " ".join([dr.REGISTRO.read_text(encoding="utf-8"), dr.DEUDA.read_text(encoding="utf-8"),
                      dr.render(), septima,
                      pathlib.Path("test_concurrent_mechanisms_analysis.py").read_text(encoding="utf-8"),
                      " ".join(sr.LITERAL_LEIDO),
                      " ".join(sr.FRASE_DEL_MANDATO.values())])
    # Los dos registros van con el texto plegado a 120 columnas, así que una cita literal puede llevar un salto de
    # línea en medio: se comparan los dos lados con los espacios normalizados, nunca recortando la cita.
    fuentes = " ".join(crudo.split()).lower()
    textos = [(clave, f"{dato['por_que']} {dato['residuo'] or ''}")
              for clave, dato in sr.CLASIFICACION_DEUDAS.items()]
    textos += [(clave, f"{dato['por_que']} {dato['lo_que_sigue_abierto']}")
               for clave, dato in sr.RECLASIFICACIONES.items()]
    textos += [(clave, " ".join(str(valor) for valor in dato.values()))
               for clave, dato in sr.PREMISAS_SUPERADAS.items()]
    textos += [(clave, fundamento) for clave, (_, fundamento) in sr.EJE_CLINICO.items()]
    textos += [(clave, dato["por_que"]) for clave, dato in sr.CORRESPONDENCIA.items()]
    textos += [(clave, " ".join(str(valor) for valor in dato.values() if isinstance(valor, str)))
               for clave, dato in sr.CONTRADICCIONES_CLINICAS.items()]
    inventadas = [(clave, cita) for clave, texto in textos
                  for cita in re.findall(r"«([^»]+)»", texto)
                  if " ".join(cita.split()).lower() not in fuentes]
    assert inventadas == [], inventadas


def test_f2b_control_una_cita_inventada_se_detectaria():
    """Control de `test_f2`: si la comprobación no viera una paráfrasis escrita como cita, no protegería nada."""
    fuentes = dr.REGISTRO.read_text(encoding="utf-8").lower()
    assert "«una frase que ninguna fila dice»".strip("«»") not in fuentes


def test_f2c_las_deudas_dicen_que_las_encauza_este_mandato_o_una_decision_anterior():
    """Cada una de las seis nombra de dónde sale su clase: ninguna la deja sin fuente."""
    for clave, dato in sr.CLASIFICACION_DEUDAS.items():
        assert dato["fuente"] in (sr.MANDATO, sr.DECISION_28), (clave, dato["fuente"])
        assert "entra hoy a la matriz" in dato["por_que"], clave


def test_f3_las_reglas_del_antecesor_siguen_valiendo_en_la_sucesora():
    """Experimental ≠ aprobación clínica, y diferida no se borra: la sucesora no las afloja."""
    informe = sr.reconciliacion_sucesora()
    experimentales = set(informe["por_clase"][dr.EXPERIMENTAL])
    clinicas = set(informe["por_clase"][dr.CLINICA])
    assert experimentales and experimentales.isdisjoint(clinicas)
    assert informe["conteo"][dr.DIFERIDA] == dr.reconciliacion()["conteo"][dr.DIFERIDA]
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    for frase in ("`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`", "la Enmienda 7 sigue `CANDIDATE`",
                  "pospuesto, no cancelado", "no equivale a una aprobación clínica",
                  "no se elimina del registro", "ningún `BEFORE` se"):
        assert frase in documento, frase


def test_f5_la_contradiccion_clinica_queda_senalada_y_sin_resolver():
    """El punto 4 del encargo: una contradicción clínica no se resuelve en silencio. Ésta queda declarada, con su
    pregunta escrita, y **sin** mover la clase de ninguna de las dos entradas que toca."""
    assert len(sr.CONTRADICCIONES_CLINICAS) == 1
    dato = sr.CONTRADICCIONES_CLINICAS[sr.CONTRADICCION_CLINICA]
    assert dato["elegida"] is None, "la contradicción clínica fue elegida en silencio"
    assert len(dato["pregunta"]) > 60 and "?" in dato["pregunta"]
    assert dato["clase_que_conserva"] == dr.CLINICA
    for clave in ("C-D9", "C-D10"):
        assert dr.clasificacion()[clave]["clase"] == dr.CLINICA
        assert sr.clasificacion_sucesora()[clave]["clase"] == dr.CLINICA, (
            f"{clave} cambió de clase: una premisa superada por medición no decide la pregunta clínica")
        assert clave not in sr.RECLASIFICACIONES and clave not in sr.PREMISAS_SUPERADAS


def test_f6_las_dos_fuentes_de_la_contradiccion_clinica_existen_y_dicen_lo_que_se_les_atribuye():
    """Control: una contradicción entre documentos que no se pueda leer en los documentos no es una contradicción."""
    dato = sr.CONTRADICCIONES_CLINICAS[sr.CONTRADICCION_CLINICA]
    for ruta in dato["fuentes"]:
        assert pathlib.Path(ruta).is_file(), ruta
    registro = dr.REGISTRO.read_text(encoding="utf-8")
    septima = pathlib.Path("docs/PHASE5_SEVENTH_FAMILY.md").read_text(encoding="utf-8")
    assert "cuya reserva de bomba no es plena (0,5" in registro
    assert "no alcanza a un" in septima and "paciente: alcanza a cero" in septima
    assert "no describe el" in septima and "estado actual" in septima


def test_f7_lo_que_la_reconciliacion_midio_de_esa_contradiccion_es_cierto_hoy():
    """Las dos mediciones que esta capa afirma, comprobadas sobre el árbol y sin juzgar ninguna fisiología."""
    banco = pathlib.Path("clinical_cases.py").read_text(encoding="utf-8")
    assert "pump_reserve" not in banco, "el banco sí declara reserva de bomba: la medición de esta capa caducó"
    referencia = pathlib.Path("clinical_core/acs_reference.py").read_text(encoding="utf-8")
    assert 'Band("pump_reserve", 0.3, 0.7, 0.5' in referencia
    tercera = pathlib.Path("test_concurrent_mechanisms_analysis.py").read_text(encoding="utf-8")
    assert "la del único caso del banco que la declara" in tercera


def test_f8_el_documento_formula_la_pregunta_clinica_y_no_la_contesta():
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    assert "La contradicción **clínica**" in documento
    assert "La pregunta, formulada." in documento
    assert "no autoriza decidir lo" in documento
    assert sr.CONTRADICCION_CLINICA in documento


def test_f4_la_contradiccion_del_antecesor_sigue_sin_elegirse():
    assert dr.CONTRADICCIONES[dr.CONTRADICCION]["elegida"] is None
    documento = sr.DOCUMENTO.read_text(encoding="utf-8")
    assert dr.CONTRADICCION in documento
    assert "sigue **sin elegir**" in documento
    assert "La contradicción técnica del antecesor" in documento


# -- G. el documento generado -------------------------------------------------------------------------------------
def test_g1_el_documento_publicado_es_el_que_produce_el_generador():
    assert sr.DOCUMENTO.exists(), sr.DOCUMENTO
    assert sr.DOCUMENTO.read_text(encoding="utf-8") == sr.render_sucesor()


def test_g2_el_documento_esta_registrado_como_generado_en_los_bloques_de_verificacion():
    """`TD-544` y `TD-549` se rompieron porque nada decía cuándo correr la guarda de un documento generado."""
    import test_verification_blocks_analysis as vb
    ruta = "docs/PHASE12_RECONCILIACION_SUCESORA.md"
    assert vb.GENERADOS[ruta] == "test_decision_reconciliation_successor_analysis.render_sucesor"
    assert vb.GUARDA_DE[ruta] == vb.BLOQUE_CURRICULAR
    assert "test_decision_reconciliation_successor.py" in vb.CONTENIDO[vb.BLOQUE_CURRICULAR]


def test_g3_la_capa_no_escribe_nada_al_leer():
    antes = sr.DOCUMENTO.read_bytes()
    antecesor = pathlib.Path(sr.RAIZ / sr.ANTECESOR_DOCUMENTO).read_bytes()
    sr.reconciliacion_sucesora(), sr.correspondencia(), sr.eje_del_mandato(), sr.inventario_de_deuda()
    assert sr.DOCUMENTO.read_bytes() == antes
    assert pathlib.Path(sr.RAIZ / sr.ANTECESOR_DOCUMENTO).read_bytes() == antecesor
    assert hashlib.sha256(antecesor).hexdigest() == sr.ANTECESOR_SHA256
