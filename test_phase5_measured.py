"""Que las huellas que los cuatro documentos publican son las que el arnés produce hoy.

Una huella que no cuadra significa una de dos cosas, y las dos importan: o una medición cambió y el documento no, o
el documento cambió una cifra a mano. Ninguna de las dos se arregla moviendo la huella sin decir por qué.
"""
from __future__ import annotations

import pytest

from phase5_families import measured as me
from test_lineage_gate import lineage_gate  # noqa: F401


@pytest.mark.parametrize("name", me.NAMES)
def test_p5_m01_la_huella_publicada_es_la_que_el_arnes_produce(name):
    assert me.fingerprint(me.measured(name)) == me.PUBLISHED[name]


@pytest.mark.parametrize("name", me.NAMES)
def test_p5_m02_dos_corridas_de_la_misma_medicion_dan_la_misma_huella(name):
    assert me.fingerprint(me.measured(name)) == me.fingerprint(me.measured(name))


#: TD-455 (adaptación declarada, 2026-12-22): los registros `PHASE5*` que existen, y de qué línea es cada uno.
#: La aserción original de `test_p5_m03` era «ningún registro del índice se llama PHASE5», y era cierta cuando se
#: escribió porque esta capa era la única etapa 5 que existía. Dejó de serlo el mismo día, y **con razón**: el cierre
#: de la hemorragia digestiva y el segundo lote de enrutado sellaron los suyos, que `FD-GI5` y `FD-ROUTE2-15`
#: aceptan. La aserción probaba una propiedad del repositorio entero para sostener una propiedad de ESTA etapa.
#: Ahora se nombra el conjunto: si aparece uno nuevo, esta prueba cae, y si el nuevo es de esta capa, cae por el
#: nombre. Lo que protege —que la capa de familias no sella nada— queda protegido, y además pasa a ser comprobable.
REGISTROS_PHASE5_DE_OTRAS_LINEAS = frozenset({
    "PHASE5_GI_CLOSURE.json",                     # cierre progresivo de la hemorragia digestiva
    "PHASE5_ROUTED_READER_REACH.json",            # cuántas veces cada lector enrutado llega a la vista
    "PHASE5_ROUTING_EXECUTION_FREQUENCY.json",    # frecuencia de ejecución real de cada sitio del censo
    # Los dos sucesores del 2026-12-23 (TD-481), de la misma línea de enrutado: la promoción de la Enmienda 5 movió
    # uno de los tres archivos del código generador de esos dos registros, y el contrato pide una representación
    # nueva en vez de reescribir la primera. Tampoco son de esta capa.
    "PHASE5_ROUTED_READER_REACH_SUCCESSOR.json",
    "PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json",
})


def test_p5_m03_esta_etapa_no_anade_ningun_registro_sellado():
    """Y por tanto no mueve el índice de registros históricos ni el digesto de todas sus entradas."""
    import json
    import pathlib
    assert me.ADDS_A_SEALED_RECORD is False and me.MOVES_THE_HISTORICAL_INDEX is False
    import historical_records as hr
    import test_phase3_historical_record_versioning as hv
    index = json.loads(pathlib.Path("docs/revision/HISTORICAL_RECORD_INDEX.json").read_text(encoding="utf-8"))
    # El digesto fijado sigue cubriendo el índice: nadie lo movió sin actualizarlo. Esta aserción NO se toca.
    assert hr.entries_digest(index) == hv.ALL_ENTRIES_DIGEST
    # Los `PHASE5*` que existen son EXACTAMENTE los de las otras líneas, en el índice y en el disco. Uno nuevo
    # -de esta capa o de cualquier otra- pone esta prueba en rojo, que es lo que hace que la lista valga algo.
    # `TD-498`, 2026-12-27: el filtro del índice decía `"PHASE5" in name` y el del disco `glob("PHASE5*")`, que no
    # son lo mismo. La consolidación lo destapó: trajo `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL`
    # --el gemelo de `TD-492`, cuyo nombre MENCIONA la línea pero no es un registro `PHASE5*`-- y el índice lo contaba
    # mientras el disco no. Ahora los dos filtros son el mismo prefijo, que es lo que la lista siempre quiso decir. La
    # guarda sigue mordiendo igual: un `PHASE5*` nuevo, de esta capa o de cualquier otra, la pone en rojo.
    en_el_indice = {str(name) for name in index["records"] if str(name).startswith("PHASE5")}
    assert en_el_indice == set(REGISTROS_PHASE5_DE_OTRAS_LINEAS), sorted(en_el_indice)
    en_el_disco = {path.name for path in pathlib.Path("docs/revision").glob("PHASE5*")}
    assert en_el_disco == set(REGISTROS_PHASE5_DE_OTRAS_LINEAS), sorted(en_el_disco)
    # Y ninguno de ellos lo nombra esta capa: lo que la etapa declara de sí misma sigue siendo lo que se comprueba.
    for fuente in sorted(pathlib.Path("phase5_families").glob("*.py")):
        texto = fuente.read_text(encoding="utf-8")
        for registro in sorted(REGISTROS_PHASE5_DE_OTRAS_LINEAS):
            assert registro not in texto, (fuente.name, registro)


def test_p5_m04_una_medicion_que_no_existe_se_rechaza_por_nombre():
    with pytest.raises(KeyError):
        me.measured("something_else")


# -- Lo que esta etapa afirma DEL NÚCLEO se lee del núcleo, no se declara aquí -------------------------------------

def test_p5_m05_ningun_modulo_del_nucleo_escribe_el_canal_de_glucosa():
    """La premisa de la línea de la hipoglucemia: el canal existe y nadie en el núcleo lo escribe."""
    import pathlib
    import re
    hits = []
    for path in sorted(pathlib.Path("clinical_core").rglob("*.py")):
        if path.name.endswith("_report.py"):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"ChannelDelta\(\s*Channel\.GLUCOSE", line):
                hits.append(f"{path}:{number}")
    assert hits == []
    from clinical_core.integration import CHANNEL_BOUNDS
    from clinical_core.state import Channel
    assert CHANNEL_BOUNDS[Channel.GLUCOSE][:2] == (15.0, 350.0)       # el canal existe, con sus límites


def test_p5_m06_el_nucleo_dice_de_si_mismo_que_ningun_escritor_de_familia_toca_la_mecanica():
    """La premisa de la línea del edema, citada del propio núcleo y no de este documento."""
    from clinical_core import respiratory_mechanics as mc
    assert "no family writer exists" in mc.INTERFACE["families"]
    assert "oedema mechanics" in mc.INTERFACE["families"]
    assert "aux.mechanics_efficiency" in mc.INTERFACE["target"]


def test_p5_m07_el_nucleo_declara_la_ranura_de_la_magnitud_distributiva_como_UNSET():
    """La premisa de la línea distributiva, leída de `distributive_tone` y no afirmada aquí."""
    from clinical_core import distributive_tone as dt
    assert "UNSET and not approved" in dt.UNSET_MAGNITUDES["anaphylaxis_tone_loss"]
    assert "no family writer exists" in dt.UNSET_MAGNITUDES["anaphylaxis_tone_loss"]
    assert set(dt.AUTHORED) == {"anaphylaxis_29f", "anaphylaxis_63m_betablocked"}
    assert dt.NEW_PROFILE_FIELD == "vasodilatory_burden_to_tone_gain"


def test_p5_m08_el_paquete_no_mueve_el_censo_sellado_de_modulos_raiz():
    import test_physiology_provenance as pp
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29, `TD-763`, FD-A7-19]* De **369** a **370**: lo movió `runtime_respiratory_view.py`, el módulo
    # raíz de producción que entró el 2026-12-29 con el lote de observables respiratorios, y este pin no se
    # actualizó con él. Medido, no supuesto: el censo cuenta los `*.py` de la raíz que NO empiezan por `test_`, y
    # ese archivo es el más nuevo de los 370 (`git log --diff-filter=A`). Lo que la prueba protege no cambia: que
    # ESTE paquete no añada ninguno. Era roja antes de este trabajo, en el árbol base y también en `01e61a07`.
    assert pp.reader_census()["application_root_modules"] == 370


def test_p5_m09_el_nucleo_activo_sigue_siendo_el_que_el_linaje_declara_y_se_recalcula():
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    verdict = ev.core_lineage_verdict()
    # *[`TD-1050`, 2026-12-31: era `== "PHASE2_AMENDMENT_5"` y hoy el núcleo activo es la Enmienda 8. Un pin al
    # miembro más nuevo del linaje envejece con cada etapa que otra línea abre; la forma que no envejece es la de
    # `TD-1000`: que el núcleo activo SEA el que el linaje declara, comprobando además su pertenencia. Lo que la
    # sección exige --que ese núcleo **recalcule** su digesto y que el cierre histórico verifique-- sigue entero,
    # abajo, que es lo que hace que esto no sea una igualdad vacía.]*
    assert verdict["active_core"] == rs.CORE_LINEAGE[-1].version_id
    assert verdict["active_core"] in {member.version_id for member in rs.CORE_LINEAGE}
    assert verdict["active_core_recomputes"] is True            # las fuentes del núcleo dan su digesto declarado
    assert verdict["historical_closure_verifies"] is True
    assert rs.LIVE_FAMILIES == ("gi_bleed", "opioid")
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
