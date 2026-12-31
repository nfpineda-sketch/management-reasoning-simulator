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
    assert "CoreLineageNotCertified" in texto and "CANDIDATE" in texto
    assert rs.CORE_LINEAGE[-1].version_id in texto, rs.CORE_LINEAGE[-1].version_id
    # y no se quedó también el nombre del miembro anterior, que sería la desincronización a medias
    anteriores = {version.version_id for version in rs.CORE_LINEAGE[:-1]}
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
