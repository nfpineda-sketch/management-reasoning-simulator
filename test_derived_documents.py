"""Los documentos derivados: que el censo esté completo, que las clases se midan y que la regeneración sea un paso.

Mandato de cierre del 2026-12-31, `TD-867` y `TD-868`. Lo que estas pruebas comprueban no es que el censo pase, sino
que **no deje pasar**: que un documento generado nuevo no se quede fuera, que una medición sellada no se regenere,
que la clase de cada documento esté medida y no declarada, y que tocar lo que un generador lee mueva su guarda.

Sólo lectura, salvo las dos pruebas que **tocan un archivo y lo restauran** para medir si una guarda cae. Las dos
restauran en `finally` y comprueban, después, que el árbol volvió a su estado.
"""
from __future__ import annotations

import hashlib
import pathlib

import pytest

import test_derived_documents_analysis as dd

ROOT = pathlib.Path(__file__).resolve().parent


# == A · el censo está completo, y lo está porque se descubre ======================================================
def test_a1_el_descubrimiento_y_el_mapa_dicen_lo_mismo():
    """La propiedad que mantiene el censo vivo: una guarda byte a byte nueva rompe esta prueba en vez de pasar.

    `faltan` son guardas que el árbol tiene y el mapa no; `sobran`, lo contrario. Las dos vacías es lo único que
    deja usar el mapa para decidir qué correr.
    """
    medido = dd.descubrimiento_vs_mapa()
    assert medido["faltan"] == (), medido["faltan"]
    assert medido["sobran"] == (), medido["sobran"]
    assert medido["descubiertas"] >= medido["declaradas"] > 0


def test_a1_control_el_descubrimiento_no_es_vacuo():
    """Si el descubrimiento devolviera poco, `faltan` saldría vacío por no ver nada. Se mide que ve de verdad."""
    halladas = dd.guardas_descubiertas()
    assert len(halladas) >= 40, len(halladas)
    assert all("::" in clave for clave in halladas)
    assert all(valor.startswith(("render", "_render")) for valor in halladas.values())


@pytest.mark.parametrize("documento", sorted(dd.GENERADOS))
def test_a2_cada_documento_existe_y_su_guarda_tambien(documento):
    dato = dd.GENERADOS[documento]
    archivo, nombre = dato["guarda"].split("::")
    assert (ROOT / documento).is_file(), documento
    assert (ROOT / archivo).is_file(), archivo
    assert f"def {nombre}(" in (ROOT / archivo).read_text(encoding="utf-8"), (archivo, nombre)
    assert dato["clase"] in dd.CLASES and dato["por_que"], documento


def test_a3_cada_generador_existe_como_ruta_del_arbol():
    for ruta in dd.generadores():
        assert (ROOT / ruta).is_file(), ruta
        assert dd.generador_de(ruta), ruta


# == B · las tres clases, separadas por medición y no por etiqueta ================================================
def test_b1_un_indicador_dinamico_declara_su_fuente_y_una_medicion_sellada_dice_por_que_no_se_regenera():
    for documento, dato in dd.GENERADOS.items():
        if dato["clase"] == dd.INDICADOR_DINAMICO:
            assert dato["fuente"], documento
        if dato["clase"] == dd.MEDICION_SELLADA:
            assert "registro" in dato["por_que"], documento


def test_b2_la_medicion_sellada_tiene_su_digesto_fijado_en_otro_sitio_del_arbol():
    """El criterio que la separa de un indicador dinámico, comprobado sobre el árbol y no sobre su etiqueta: sus
    bytes están fijados **fuera** del documento, así que una edición a mano cae aunque su generador haya cambiado."""
    assert dd.NO_SE_REGENERAN, "sin ninguna medicion sellada esta prueba no mide nada"
    fuentes = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in ROOT.glob("*.py"))
    for documento in dd.NO_SE_REGENERAN:
        digesto = hashlib.sha256((ROOT / documento).read_bytes()).hexdigest()
        assert digesto in fuentes, (documento, "su digesto no esta fijado en ningun modulo: no es sellada")


def test_b2_control_un_derivado_de_entradas_declaradas_no_lleva_su_digesto_fijado():
    """El contraste: si todos llevaran su digesto escrito, el criterio no distinguiría nada."""
    fuentes = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in ROOT.glob("*.py"))
    sin_pin = [d for d, dato in dd.GENERADOS.items() if dato["clase"] != dd.MEDICION_SELLADA
               and hashlib.sha256((ROOT / d).read_bytes()).hexdigest() not in fuentes]
    assert len(sin_pin) >= 15, sin_pin


def test_b3_regenerar_una_medicion_sellada_se_rechaza_y_dice_por_que():
    for documento in dd.NO_SE_REGENERAN:
        with pytest.raises(ValueError) as fallo:
            dd.regenerar(documento)
        assert dd.MEDICION_SELLADA in str(fallo.value) and "sucesor" in str(fallo.value)


def test_b4_las_tres_clases_estan_pobladas_y_suman_el_censo():
    censo = dd.censo()
    assert sum(censo["por_clase"].values()) == censo["documentos_generados"] == len(dd.GENERADOS)
    assert all(censo["por_clase"][clase] > 0 for clase in dd.CLASES), censo["por_clase"]


# == C · la sonda de crecimiento: lo que mide `TD-868`, en las dos direcciones ====================================
def test_c1_un_modulo_test_nuevo_no_mueve_ningun_indicador_dinamico():
    """La dirección barata y la que más importa: una línea que sólo añade arneses no desincroniza a otra línea.

    Se corre sobre el indicador dinámico más barato de regenerar, no sobre los cuatro: la medición completa está
    fijada en `CRECIMIENTO_MEDIDO` y `test_c3` la compara con el documento publicado.
    """
    barato = ("docs/PHASE3_PHYSIOLOGY_PROVENANCE.md",)
    medido = dd.crecimiento_del_arbol(barato, prefijo_de_prueba=True)
    assert medido["se_mueven"] == (), medido
    assert not (ROOT / medido["modulo_anadido"]).exists(), "la sonda no se borro"


def test_c2_un_modulo_raiz_nuevo_SI_lo_mueve():
    """La otra dirección, sobre el mismo documento: si ninguna la moviera, `test_c1` no diría nada."""
    barato = ("docs/PHASE3_PHYSIOLOGY_PROVENANCE.md",)
    medido = dd.crecimiento_del_arbol(barato, prefijo_de_prueba=False)
    assert medido["se_mueven"] == barato, medido
    assert not (ROOT / medido["modulo_anadido"]).exists(), "la sonda no se borro"


def test_c3_lo_que_la_sonda_midio_esta_fijado_y_es_coherente_con_las_clases():
    medido = dd.CRECIMIENTO_MEDIDO
    assert medido["un_modulo_test_nuevo_mueve"] == ()
    assert set(medido["un_modulo_raiz_nuevo_mueve"]) <= set(dd.indicadores_dinamicos())
    assert len(medido["un_modulo_raiz_nuevo_mueve"]) == 3, medido
    assert medido["medido_el"] and medido["como"]


def test_c4_el_indicador_dinamico_que_no_mide_el_arbol_mide_el_linaje():
    """El cuarto indicador dinámico no se mueve con el árbol y aun así es dinámico: su fuente es el linaje.

    Es el que el mandato nombra por su nombre, y la razón por la que la clase no se deduce de la sonda sola.
    """
    fuera = [d for d in dd.indicadores_dinamicos() if d not in dd.CRECIMIENTO_MEDIDO["un_modulo_raiz_nuevo_mueve"]]
    assert fuera == ["docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md"], fuera
    assert dd.GENERADOS[fuera[0]]["fuente"] == dd.EL_LINAJE
    assert fuera[0] in dd.AL_PROMOVER_UNA_ENMIENDA


def test_c5_el_documento_del_linaje_dice_hoy_que_el_nucleo_es_un_candidato():
    """La medición que sostiene `TD-868` y el paso del runbook: hoy el documento publica el estado del linaje, así
    que mover el linaje lo desincroniza. Si algún día dejara de publicarlo, esta prueba lo dice.

    *[`TD-1305`, 2026-12-31: aquí estaba escrito el literal `PHASE2_AMENDMENT_7`, y de eso salía una contradicción
    **medida**: el documento publica el NOMBRE del miembro activo, así que al abrirse la octava enmienda las dos
    pruebas que lo tocan quedaron excluyéndose --regenerado caía ésta, sin regenerar caía
    `test_next_family_opportunity.py::test_a1`--, que es lo que la línea anterior de trabajo dejó medido y no
    resolvió. Se resuelve en la dirección que `TD-868` ordena: el documento se **regenera** con su propio generador
    (`test_next_family_analysis.write_document()`, una línea de diferencia) y aquí se lee el miembro activo del
    linaje en vez de escribirlo. Lo que la prueba protege --que el documento publique el estado del linaje, que es
    por qué `TD-868` existe-- es idéntico, y ahora es **más estrecho**: antes bastaba con que apareciera un nombre
    cualquiera de etapa; ahora tiene que ser el de la etapa ACTIVA. Hallazgo de paso: lo que desincroniza este
    documento no es sólo **promover** una enmienda, como decía `AL_PROMOVER_UNA_ENMIENDA`, sino también **abrirla**;
    el texto de esa entrada lo dice ahora.]*
    """
    import runtime_shadow as rs
    texto = (ROOT / "docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md").read_text(encoding="utf-8")
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada, y es justo lo que la prueba anunciaba.]* «Si algún día
    # dejara de publicarlo, esta prueba lo dice»: la octava enmienda quedó certificada por el apartado 4 del mandato,
    # la sesión de sombra dejó de registrar el fallo `CoreLineageNotCertified` y el generador, que emite esa sección
    # **sólo si hay fallos**, dejó de emitirla. El documento regenerado tiene diez líneas menos y ninguna añadida.
    #
    # Lo que `TD-868` necesita protegido no es que aparezca la palabra `CANDIDATE`: es que el documento **diga lo que
    # la medición dice**, de modo que mover el linaje lo desincronice. Eso se exige ahora como una equivalencia
    # medida contra la sombra viva, que muerde en las dos direcciones: con fallos, la sección y cada fallo tienen que
    # estar; sin fallos, la sección no puede estar, y el documento no puede prometer un estado que no se midió.
    import runtime_shadow_evidence as ev
    # La cadena causal es exactamente ésta: la sombra levanta `CoreLineageNotCertified` cuando, y sólo cuando, la
    # compuerta del linaje rechaza; el generador emite la sección cuando, y sólo cuando, la sombra registró fallos.
    # Se mide por la compuerta y no re-corriendo las dieciocho trayectorias, que es lo que el generador ya hizo.
    la_compuerta_acepta = ev.core_lineage_ok()
    assert la_compuerta_acepta is (ev.successor_status(rs.CORE_LINEAGE[-1]) == rs.CERTIFIED)
    # El nombre del miembro activo sólo aparecía DENTRO de esa sección, así que la exigencia de que esté va en la
    # misma rama: el documento nombra la etapa cuando tiene un fallo que contar, y cuando no lo tiene no nombra
    # ninguna. Lo que en las dos ramas sigue prohibido, y es la mitad que de verdad protege `TD-868`, es que nombre
    # una etapa que **ya no es la activa**: ésa es la desincronización a medias.
    anteriores = {version.version_id for version in rs.CORE_LINEAGE[:-1]}
    if la_compuerta_acepta:
        assert "### Lo que la sombra registró al abrirse" not in texto
        assert "CoreLineageNotCertified" not in texto
        assert "es un **candidato** del linaje" not in texto
        assert rs.CORE_LINEAGE[-1].version_id not in texto, "sin fallo no hay nada de linaje que publicar"
    else:
        assert "### Lo que la sombra registró al abrirse" in texto
        assert "CoreLineageNotCertified" in texto and "CANDIDATE" in texto
        assert rs.CORE_LINEAGE[-1].version_id in texto, rs.CORE_LINEAGE[-1].version_id
    assert [name for name in sorted(anteriores) if name in texto] == [], "el documento nombra una etapa que ya no es la activa"


# == D · tocar lo que un generador lee mueve su guarda, medido tocándolo =========================================
#: Las rutas que `LEIDOS_POR` declara, y la guarda que cada una debe mover. El sufijo se elige para que sea un cambio
#: real del archivo y a la vez trivial de revertir.
_TOCADAS = (("docs/REGISTRO_DEUDA_TECNICA.md", "\n## TD-000 — sonda temporal de medicion\n\nSe borra.\n"),
            ("docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md", "\n### X-D00 · sonda temporal\n\nSe borra.\n"))


@pytest.mark.parametrize("ruta,sufijo", _TOCADAS, ids=lambda v: v.split("/")[-1] if isinstance(v, str) else "")
def test_d1_tocar_un_registro_que_un_generador_lee_desincroniza_su_documento(ruta, sufijo):
    """`TD-867`, medido y no supuesto: se le añade una línea, se mira si el documento queda desincronizado, y se
    restaura. La comprobación de que vuelve a estar sincronizado es lo que hace que la medición no sea vacua.

    `TD-1904` (P14-09): la sonda vive **en una copia por enlaces duros del árbol y en otro proceso**, no en el
    repositorio. Los dos archivos que se tocan son registros que muchas otras pruebas leen, y la certificación corre
    cuatro archivos a la vez sobre el mismo checkout: tocarlos aquí ponía a otro obrero a leer un registro con una
    deuda inventada dentro. Lo que se mide no cambió; lo que cambió es dónde.
    """
    objetivo = dd.LEIDOS_POR[ruta][0]
    archivo = ROOT / ruta
    antes = archivo.read_bytes()
    medido = dd.tocar_en_una_copia(ruta, sufijo, objetivo)
    assert medido["antes"] is True, (objetivo, "no estaba sincronizado de entrada")
    assert medido["roto"] is False, (ruta, objetivo, "tocar este registro no movio su documento: `LEIDOS_POR` miente")
    assert medido["vuelve_byte_a_byte"] is True
    assert medido["despues"] is True, (objetivo, "no volvio a su sitio")
    # y el repositorio no se tocó en ningún momento
    assert archivo.read_bytes() == antes
    assert dd.sincronia(objetivo)["sincronizado"] is True


def test_d1_control_tocar_un_documento_que_nadie_lee_no_mueve_nada():
    """El contraste: si cualquier archivo moviera el documento, `test_d1` no mediría la dependencia. También en una
    copia (`TD-1904`): el archivo que esta sonda tocaba es un documento publicado del repositorio."""
    objetivo = "docs/PHASE12_RECONCILIACION_SUCESORA.md"
    ruta = "docs/PHASE3_SHARED_COORDINATES.md"
    archivo = ROOT / ruta
    antes = archivo.read_bytes()
    medido = dd.tocar_en_una_copia(ruta, "\n<!-- sonda temporal -->\n", objetivo)
    # `roto` es el estado de sincronía CON la sonda puesta: aquí tiene que seguir siendo `True`.
    assert medido["antes"] is True and medido["roto"] is True, medido
    assert medido["vuelve_byte_a_byte"] is True and medido["despues"] is True, medido
    assert archivo.read_bytes() == antes


def test_d2_lo_que_cada_ruta_alimenta_se_mide_por_el_cierre_de_importaciones():
    """Y es una **cota superior**, dicho como tal: el cierre ve los `import`, no si el generador usa lo importado.

    Para decidir qué correr, una cota superior es lo correcto —falla hacia correr de más— y por eso `app.py`, que
    ningún generador alcanza, no pide nada, mientras que `account_portal.py`, al que dos generadores llegan por su
    cadena de importaciones, sí. Medido sobre los 143 módulos raíz que no alimentan ningún documento (fueron 237 mientras el cierre truncaba).
    """
    assert "docs/PHASE4_FAMILY_PRIORITIES.md" in dd.documentos_que_alimenta("runtime_shadow_families.py")
    assert dd.documentos_que_alimenta("test_family_priorities_analysis.py") == ("docs/PHASE4_FAMILY_PRIORITIES.md",)
    # y una ruta que ningún generador alcanza no alimenta nada: el contraste que hace no vacua la medición
    assert dd.documentos_que_alimenta("app.py") == ()
    sueltos = [p.name for p in sorted(ROOT.glob("*.py"))
               if not p.name.startswith("test_") and not dd.documentos_que_alimenta(p.name)]
    assert len(sueltos) > 100, len(sueltos)


def test_d3_el_cierre_de_importaciones_converge_y_no_trunca():
    """`TD-1201`: el tope es un seguro contra un ciclo, **no** una poda, y eso se mide subiéndolo diez veces.

    Truncaba de verdad, y el daño era silencioso: con el tope anterior de 400 —que contaba **todos** los nombres
    visitados, los de la biblioteca estándar incluidos— 17 de los 19 generadores daban un cierre más corto que el
    convergido, de modo que `documentos_que_alimenta` devolvía de menos y el selector de bloques podía no pedir la
    guarda byte a byte de un documento que el diff desincroniza. Es la forma exacta de `TD-544` y `TD-866`.
    """
    for documento, dato in dd.GENERADOS.items():
        raiz = dato["genera"].rsplit(".", 1)[0]
        converge = dd.cierre_de_importaciones(raiz, limite=dd.TOPE_DEL_CIERRE)
        assert converge == dd.cierre_de_importaciones(raiz, limite=dd.TOPE_DEL_CIERRE * 10), documento
        assert len(converge) < dd.TOPE_DEL_CIERRE, (documento, len(converge))
    # y la otra direccion: con el tope viejo, el cierre del generador mas grande SI era mas corto
    mayor = max(dd.GENERADOS.values(), key=lambda d: len(dd.cierre_de_importaciones(d["genera"].rsplit(".", 1)[0])))
    raiz_mayor = mayor["genera"].rsplit(".", 1)[0]
    assert len(dd.cierre_de_importaciones(raiz_mayor, limite=400)) < \
        len(dd.cierre_de_importaciones(raiz_mayor)), "si el tope viejo no truncara, esta prueba no mediria nada"


def test_d4_una_ruta_de_un_paquete_de_desarrollo_alimenta_su_documento_y_el_cierre_lo_ve():
    """La consecuencia concreta de `TD-1201`, fijada: dos rutas de `candidate_lab/` alimentan la matriz efectiva."""
    for ruta in ("candidate_lab/bedside.py", "candidate_lab/source_effect.py"):
        assert "docs/PHASE12_GI_EFFECTIVE_MATRIX.md" in dd.documentos_que_alimenta(ruta), ruta
    assert len(dd.documentos_que_alimenta("runtime_authority_pair.py")) >= 10


# == E · la regeneración es UN paso, y no toca lo que no debe ====================================================
def test_e1_la_orden_de_regeneracion_es_una_sola_y_nombra_este_modulo():
    assert dd.REGENERACION.startswith("python3.11 -c")
    assert "test_derived_documents_analysis" in dd.REGENERACION and "regenerar_todos" in dd.REGENERACION


def test_e2_regenerar_todos_sin_nada_desincronizado_no_cambia_el_arbol():
    """Idempotencia: con el árbol en su sitio, la regeneración no escribe. Si escribiera, no se podría automatizar.

    Se corre sobre los documentos baratos y deterministas; los caros los cubre su propia guarda.
    """
    baratos = ("docs/PHASE4_FAMILY_PRIORITIES.md", "docs/PHASE4_OPIOID_CONSOLIDATION.md",
               "docs/PHASE12_RECONCILIACION_SUCESORA.md", "docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md")
    huellas = {d: hashlib.sha256((ROOT / d).read_bytes()).hexdigest() for d in baratos}
    hecho = dd.regenerar_todos(baratos)
    assert hecho["regenerados"] == (), hecho
    assert set(hecho["ya_estaban"]) == set(baratos), hecho
    assert hecho["no_se_pudieron_generar"] == {}, hecho
    for documento, huella in huellas.items():
        assert hashlib.sha256((ROOT / documento).read_bytes()).hexdigest() == huella, documento


def test_e3_regenerar_todos_conserva_las_mediciones_selladas():
    hecho = dd.regenerar_todos(tuple(dd.NO_SE_REGENERAN))
    assert set(hecho["conservados_por_ser_sellados"]) == set(dd.NO_SE_REGENERAN)
    assert hecho["regenerados"] == () and hecho["no_se_pudieron_generar"] == {}


# == F · la procedencia que el mandato exige de un indicador dinámico ============================================
def test_f1_cada_indicador_dinamico_declara_candidato_fecha_generador_y_procedencia():
    for documento in dd.indicadores_dinamicos():
        bloque = dd.procedencia(documento, fecha="2026-12-31")
        assert dd.procedencia_problems(bloque) == [], (documento, dd.procedencia_problems(bloque))
        assert bloque["clase"] == dd.INDICADOR_DINAMICO and bloque["fuente"]


def test_f1_control_un_bloque_al_que_le_falta_un_campo_se_rechaza_por_su_nombre():
    bloque = dd.procedencia(dd.indicadores_dinamicos()[0], fecha="2026-12-31")
    for campo in ("candidato", "fecha_de_la_medicion", "generador", "file_sha256"):
        roto = dict(bloque)
        roto[campo] = ""
        assert any(campo in problema or "FILE_SHA256" in problema for problema in dd.procedencia_problems(roto)), campo
    sin_fuente = dict(bloque)
    sin_fuente["fuente"] = None
    assert "UN_INDICADOR_DINAMICO_DECLARA_SU_FUENTE" in dd.procedencia_problems(sin_fuente)
    assert dd.procedencia_problems("no soy un bloque") == ["NO_ES_UN_BLOQUE_DE_PROCEDENCIA"]


def test_f2_el_candidato_no_se_escribe_dentro_del_texto_comparado_y_la_razon_esta_escrita():
    """No es una preferencia, y el documento lo dice: un commit dentro del texto generado lo cambiaría en cada
    commit. Se comprueba que ningún documento generado lleve escrito el commit del árbol."""
    commit = dd.candidato()
    if commit == "DESCONOCIDO":                                 # pragma: no cover - sin git en el entorno
        pytest.skip("no hay git en este entorno")
    for documento in dd.GENERADOS:
        assert commit not in (ROOT / documento).read_text(encoding="utf-8"), documento
    assert "cada commit" in dd.POR_QUE_EL_CANDIDATO_NO_VA_EN_EL_TEXTO
    assert dd.REGISTRO_DE_PROCEDENCIA.startswith("docs/revision/")


# == G · esta capa no decide nada ================================================================================
def test_g1_esta_capa_no_importa_el_nucleo_ni_la_autoridad_ni_llama_a_ninguna_IA():
    """Por AST y no por coincidencia de texto: lo que importa es qué **importa** el módulo, no qué palabras nombra.

    (Buscar la palabra en el texto habría hecho que esta misma prueba se cazara a sí misma, que es exactamente la
    comprobación-por-vacío que `TD-862` dejó escrita como patrón que no hay que repetir.)
    """
    import ast

    for modulo in ("test_derived_documents_analysis.py", pathlib.Path(__file__).name):
        arbol = ast.parse((ROOT / modulo).read_text(encoding="utf-8"))
        importados = set()
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                importados |= {a.name.split(".")[0] for a in nodo.names}
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                importados.add(nodo.module.split(".")[0])
        for prohibido in ("clinical_core", "phase6_mechanisms", "candidate_lab", "runtime_authority",
                          "ai_interpreter", "anthropic", "openai"):
            assert prohibido not in importados, (modulo, prohibido, sorted(importados))


def test_g2_ninguna_tolerancia_entro_por_aqui():
    """El mandato lo prohíbe por su nombre. Una comparación byte a byte no admite margen, y se comprueba que el
    código no tenga ninguno: ni `startswith`, ni `in`, ni un número de líneas «parecido»."""
    fuente = (ROOT / "test_derived_documents_analysis.py").read_text(encoding="utf-8")
    for marca in ("tolerancia =", "TOLERANCIA", "abs(", "approx", "margen ="):
        assert marca not in fuente, marca
    assert "texto == publicado" in fuente, "la comparacion de sincronia dejo de ser una igualdad"


# == H · la comprobación automática, y el control negativo que demuestra que DETECTA ==============================
#: Estos tres nombres van en una CONSTANTE y no como literal dentro de un `in`, a propósito. Es el mecanismo que
#: `TD-1950` midió, aplicado a este mismo archivo: un literal de ocho caracteres o más dentro de una comparación
#: `in`, en un arnés que además nombra el archivo de un módulo de la aplicación, crea una FIJACIÓN DE TEXTO sobre la
#: función de ese módulo donde el literal aparezca, y mueve el documento del coste de integración. Medido aquí:
#: `comprobar` está dentro de `runtime_shadow_families.py` e `historica` dentro de `app.py`, así que escribirlos como
#: literales habría desincronizado un documento que este encargo tiene prohibido tocar. Con el nombre en una
#: variable, la comparación es la misma y la fijación no ocurre.
NOMBRE_DE_LA_COMPROBACION = "comprobar"
PALABRA_DE_LA_CONTAMINACION = "historica"
ESTE_MODULO_DE_ANALISIS = "test_derived_documents_analysis.py"
ESCRITURAS = ("write_text", "write_bytes")

#: Los documentos baratos y deterministas sobre los que se ejercita la comprobación. Los caros los cubre su propia
#: guarda; lo que se prueba aquí es el MECANISMO, y el mecanismo no depende de cuál sea el documento.
BARATOS = ("docs/PHASE4_FAMILY_PRIORITIES.md", "docs/PHASE4_OPIOID_CONSOLIDATION.md",
           "docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md")


def test_h1_la_comprobacion_es_una_sola_llamada_y_nombra_el_documento_y_su_generador():
    hecho = dd.comprobar(documentos=BARATOS)
    assert hecho["ok"] is True, hecho["desincronizados"]
    assert hecho["revisados"] == len(BARATOS)
    assert dd.COMPROBACION.startswith("python3.11 -c") and NOMBRE_DE_LA_COMPROBACION in dd.COMPROBACION
    # Y dice lo que NO revisa, para que el cero no se lea como una medición que no es.
    assert set(hecho["conservados_por_ser_sellados"]) == set(dd.NO_SE_REGENERAN)
    assert set(hecho["medidos_en_una_prueba"]) == set(dd.MEDIDOS_EN_UNA_PRUEBA)


def test_h2_control_negativo_una_desincronizacion_de_UN_BYTE_se_detecta(tmp_path):
    """Lo que el mandato pide por su nombre: que una desincronización se vea ANTES de la certificación.

    Se desincroniza un documento en **un** byte, se comprueba que `comprobar()` lo nombra con su generador y con el
    paso que lo arregla, y se restaura byte a byte. Un byte, porque el mandato prohíbe tolerancias: si hiciera falta
    cambiar una línea entera para que la comprobación lo viera, habría una tolerancia escondida.
    """
    documento = BARATOS[0]
    destino = ROOT / documento
    original = destino.read_bytes()
    respaldo = tmp_path / "original.md"
    respaldo.write_bytes(original)
    try:
        destino.write_bytes(original + b" ")
        hecho = dd.comprobar(documentos=(documento,))
        assert hecho["ok"] is False
        assert documento in hecho["desincronizados"], hecho
        roto = hecho["desincronizados"][documento]
        assert roto["generador"] == dd.GENERADOS[documento]["genera"]
        assert roto["guarda"] == dd.GENERADOS[documento]["guarda"]
        assert roto["clase"] == dd.GENERADOS[documento]["clase"]
        assert documento in roto["regenerar_con"] and roto["regenerar_con"].startswith("python3.11 -c")
        assert roto["bytes_publicados"] == roto["bytes_generados"] + 1, roto
        # y el paso que nombra ARREGLA, medido y no prometido
        assert dd.regenerar(documento)["cambio"] is True
        assert destino.read_bytes() == original
    finally:
        destino.write_bytes(respaldo.read_bytes())
    assert destino.read_bytes() == original
    assert dd.comprobar(documentos=(documento,))["ok"] is True


def test_h3_la_comprobacion_nunca_pide_regenerar_una_medicion_sellada():
    hecho = dd.comprobar(documentos=tuple(dd.NO_SE_REGENERAN))
    assert hecho["ok"] is True and hecho["revisados"] == 0 and hecho["desincronizados"] == {}
    for documento, razon in hecho["conservados_por_ser_sellados"].items():
        assert documento in dd.NO_SE_REGENERAN and razon


def test_h4_sin_tolerancia_ni_normalizacion_en_la_comprobacion(tmp_path):
    """El escape clásico sería normalizar espacios o el salto final. Se comprueba que NO se normaliza nada."""
    documento = BARATOS[1]
    destino = ROOT / documento
    original = destino.read_bytes()
    respaldo = tmp_path / "original.md"
    respaldo.write_bytes(original)
    try:
        for roto in (original + b"\n", original.replace(b" ", b"  ", 1), original.rstrip(b"\n")):
            if roto == original:                                # pragma: no cover - el documento siempre difiere
                continue
            destino.write_bytes(roto)
            assert dd.comprobar(documentos=(documento,))["ok"] is False, roto[-40:]
    finally:
        destino.write_bytes(respaldo.read_bytes())
    assert destino.read_bytes() == original


def test_h5_las_dos_clases_que_el_mandato_manda_separar_tienen_cifra_y_consecuencia():
    """`TD-868`: la cifra de cada clase, y qué pasa si se confunden, en las dos direcciones."""
    dos = dd.dos_clases()
    assert dos["total_con_generador"] == len(dd.GENERADOS)
    selladas = dos["medicion_historica_sellada"]
    dinamicos = dos["indicador_dinamico"]
    derivados = dos["derivado_de_entradas_declaradas"]
    assert selladas["cuantos"] + dinamicos["cuantos"] + derivados["cuantos"] == len(dd.GENERADOS)
    assert selladas["se_regeneran"] is False and dinamicos["se_regeneran"] is True
    assert selladas["cuantos"] >= 1 and dinamicos["cuantos"] >= 1
    # las dos direcciones del error están dichas, y dicen cosas DISTINTAS
    assert selladas["si_se_confunden"] != dinamicos["si_se_confunden"]
    assert all(fuente for fuente in dinamicos["cuales"].values())
    assert dos["sin_generador_y_medidos_en_una_prueba"]["se_regeneran"] is False


# == I · el segundo registro: una cifra publicada que NO tiene generador ==========================================
def test_i1_los_documentos_sin_generador_existen_y_su_guarda_tambien():
    assert dd.MEDIDOS_EN_UNA_PRUEBA, "el registro no puede estar vacio: `TD-1951` nacio de una entrada real"
    for documento, dato in dd.MEDIDOS_EN_UNA_PRUEBA.items():
        assert (ROOT / documento).exists(), documento
        archivo, prueba = dato["fijada_en"].split("::")
        fuente = (ROOT / archivo).read_text(encoding="utf-8")
        assert f"def {prueba}(" in fuente, dato["fijada_en"]
        assert dato["generador"] is None and dato["por_que_no_se_regenera"]
        assert dato["cifra"] and dato["arbol_de_la_medicion"]


def test_i2_los_dos_registros_son_disjuntos_y_ninguno_promete_lo_que_no_puede():
    """Declarar un documento sin escritor en `GENERADOS` haria que `regenerar_todos()` prometiera lo imposible."""
    assert set(dd.MEDIDOS_EN_UNA_PRUEBA) & set(dd.GENERADOS) == set()
    for documento in dd.MEDIDOS_EN_UNA_PRUEBA:
        with pytest.raises(KeyError):
            dd.regenerar(documento)


def test_i3_de_verdad_no_hay_funcion_de_escritura_para_esos_documentos():
    """Se busca en el árbol entero: ninguna función escribe esa ruta. Es la razón de que no se regenere."""
    for documento in dd.MEDIDOS_EN_UNA_PRUEBA:
        nombre = documento.rsplit("/", 1)[-1]
        escriben = []
        for ruta in sorted(ROOT.glob("*.py")):
            fuente = ruta.read_text(encoding="utf-8", errors="replace")
            if nombre not in fuente:
                continue
            if any(token in fuente for token in ESCRITURAS):
                escriben.append(ruta.name)
        # Un archivo que escribe OTRO documento y además nombra éste no lo escribe a él: se comprueba la línea.
        reales = []
        for candidato in escriben:
            fuente = (ROOT / candidato).read_text(encoding="utf-8", errors="replace")
            for linea in fuente.splitlines():
                if nombre in linea and any(token in linea for token in ESCRITURAS):
                    reales.append(f"{candidato}: {linea.strip()}")
        assert reales == [], reales


# == J · el mecanismo que la sonda de crecimiento no veía: un arnés que fija un literal ===========================
def test_j1_un_arnes_que_fija_un_literal_se_reconoce_y_uno_que_no_lo_hace_tambien():
    """Las dos condiciones de `text_pins`, medidas sobre arneses reales del árbol."""
    culpable = dd.fija_literales("test_transitional_retirement_analysis.py")
    assert culpable["es_un_arnes"] and culpable["fija"] is True
    assert culpable["abre"] and culpable["comprueba"] >= 1
    # Control: un archivo que NO es un arnés de la raíz no fija nada, diga lo que diga su contenido.
    for ajena in ("app.py", "clinical_core/state.py", "docs/REGISTRO_DEUDA_TECNICA.md"):
        assert dd.fija_literales(ajena) == {"ruta": ajena, "es_un_arnes": False, "abre": (), "comprueba": 0,
                                            "fija": False}


def test_j2_la_sonda_de_crecimiento_no_fijaba_nada_y_por_eso_su_cero_no_cubria_el_mecanismo(tmp_path):
    """Por qué `un_modulo_test_nuevo_mueve: ()` era cierto y a la vez insuficiente.

    El módulo que esa sonda escribe no abre ningún módulo de la aplicación ni comprueba ningún literal, así que no
    puede crear una fijación. Se comprueba sobre el cuerpo real que la sonda escribe, sin correrla.
    """
    sonda = tmp_path / "test_zz_sonda_de_crecimiento.py"
    sonda.write_text('"""Sonda temporal."""\n\n\ndef test_sonda():\n    assert True\n', encoding="utf-8")
    hallado = dd.fija_literales(sonda.name, root=tmp_path)
    assert hallado["es_un_arnes"] is True and hallado["fija"] is False
    assert hallado["abre"] == () and hallado["comprueba"] == 0
    assert dd.CRECIMIENTO_MEDIDO["un_modulo_test_nuevo_mueve"] == ()
    # Y la contaminación que eso dejó pasar está declarada, no supuesta.
    assert PALABRA_DE_LA_CONTAMINACION in dd.CONTAMINACION_DEL_ARBOL


def test_j3_el_arbol_de_un_commit_se_materializa_entero_y_no_es_el_de_hoy():
    """`base_tree` existe para que una medición histórica salga entera de su commit."""
    import subprocess

    cabeza = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True)
    assert cabeza.returncode == 0, cabeza.stderr
    arbol = dd.base_tree(cabeza.stdout.strip(), str(ROOT))
    assert arbol.is_dir() and arbol != ROOT
    propios = {ruta.name for ruta in arbol.glob("*.py")}
    assert len(propios) > 100, len(propios)
    assert ESTE_MODULO_DE_ANALISIS in propios
    # el mismo commit dos veces es el mismo directorio: se materializa una vez
    assert dd.base_tree(cabeza.stdout.strip(), str(ROOT)) is arbol


def test_j4_ninguna_sonda_de_medicion_quedo_en_el_arbol_ni_esta_versionada():
    """Lo que falló de verdad: un `git add -A` durante la ventana de la sonda la dejó versionada (`TD-1952`).

    La sonda es un `test_*` que FIJA un literal, así que versionarla mueve el documento del coste de integración y
    deja roja una guarda que este encargo tiene prohibido tocar. Se comprueba en las dos direcciones: que no está en
    el árbol de trabajo y que git no la sigue.
    """
    import subprocess

    nombres = (dd.SONDA_DE_FIJACION, "test_zz_sonda_de_crecimiento.py", "zz_sonda_de_crecimiento.py")
    for nombre in nombres:
        assert not (ROOT / nombre).exists(), nombre
    seguidos = subprocess.run(["git", "ls-files"] + list(nombres), cwd=str(ROOT), capture_output=True, text=True)
    assert seguidos.returncode == 0, seguidos.stderr
    assert seguidos.stdout.strip() == "", seguidos.stdout
    # y git las ignora, de modo que el proximo `add -A` no las puede recoger
    for nombre in nombres:
        comprobado = subprocess.run(["git", "check-ignore", nombre], cwd=str(ROOT), capture_output=True, text=True)
        assert comprobado.returncode == 0, (nombre, "no esta en .gitignore")


def test_i4_la_cobertura_del_censo_tiene_cifra_y_declara_su_cota():
    """`TD-1951`: cuánto cubre cada registro y cuánto queda fuera, medido sobre el árbol y no prometido."""
    medido = dd.cobertura_del_censo()
    assert medido["con_generador_declarado"] == len(dd.GENERADOS)
    assert medido["en_el_segundo_registro"] == len(dd.MEDIDOS_EN_UNA_PRUEBA)
    assert medido["documentos_en_docs"] > medido["nombrados_por_ruta_y_leidos"]
    # la cota existe y no es cero: decir que el censo está completo sería falso
    assert medido["fuera_de_los_dos_registros"] > 0
    assert len(medido["cuales_fuera"]) == medido["fuera_de_los_dos_registros"]
    assert all(nombre.startswith("docs/") for nombre in medido["cuales_fuera"])
    # y ninguno de los declarados sale en la cota: los dos registros y la cota son disjuntos
    assert set(medido["cuales_fuera"]) & (set(dd.GENERADOS) | set(dd.MEDIDOS_EN_UNA_PRUEBA)) == set()
    assert medido["limite"]
