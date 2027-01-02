"""P13-02: el control de la fuente SÍ llega al mecanismo del núcleo, y la medición publicada lo subcontaba.

QUÉ CORRIGE. `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` publica «4 de las 6 órdenes probadas llegan al mecanismo» y pone
la hemostasia endoscópica entre las que el adaptador registrado **no representa**. Medido por los dos caminos, eso
es cierto del camino de la ORDEN y falso del mecanismo: la hemostasia llega al núcleo por el camino de la
**logística**, y mueve cantidades reales.

Lo que el mandato exige en los dos sentidos: «no contabilices como integrado aquello que existe únicamente como
cálculo, candidato, destino de escritura, prueba o documento» --y su recíproco, que es lo que esto arregla: no
contabilices como desconectado lo que sí está conectado por otro camino--.

POR QUÉ EL CAMINO DE LA ORDEN ESTÁ VACÍO A PROPÓSITO. El procedimiento no lo realiza quien lo pide: la regla del
motor heredado lo ejecuta sólo una vez que gastroenterología ha sido consultada, y la latencia es la del motor y no
una inventada en la capa. Mapear además la orden de tipo `procedure` a la intervención del núcleo sería exactamente
lo que el mandato prohíbe: «no equipares solicitar una intervención con haberla realizado ni con haber conseguido su
efecto». El hueco es la representación correcta, no un defecto que haya que tapar.

SÓLO LECTURA. No escribe ningún registro, no toca `clinical_core/`, no registra ningún adaptador y no concede
ninguna autoridad.
"""

from __future__ import annotations

import os

import pytest

import runtime_shadow_families as fam
from clinical_core import integration
from clinical_core.logistics import EndoscopicHemostasis

CASOS = ("gi_bleed_57m", "gi_bleed_72f")
#: La compuerta del cierre de los cinco desenlaces, por su nombre y no copiada a mano.
GATE = "MRS_PHASE5_GI_SOURCE_CONTROL"


def _trayectoria(caso, extra=()):
    ad = fam.ADAPTERS["gi_bleed"]
    anclas, perfil = ad.anchors(caso, "committed_default"), ad.profile("committed_default")
    return integration.run(anclas, tuple(ad.writers(caso, "committed_default")) + tuple(extra), 60, perfil)


def test_a1_el_mapeo_compartido_construye_la_hemostasia_desde_el_calendario_del_motor():
    """El camino real: `family_state.endoscopy_at` -> `gi_interventions` -> la intervención del núcleo."""
    sin_endoscopia = fam.gi_interventions((), None)[0]
    assert [type(x).__name__ for x in sin_endoscopia] == []
    con_endoscopia = fam.gi_interventions((), 30)[0]
    assert [type(x).__name__ for x in con_endoscopia] == ["EndoscopicHemostasis"]
    assert con_endoscopia[0].id == "gastroenterology_endoscopy"
    assert type(con_endoscopia[0]).type_name == "endoscopic_hemostasis"


def test_a2_la_hemostasia_mueve_cantidades_reales_del_nucleo():
    """Y las mueve en la dirección correcta: menos sangre perdida y menos déficit de volumen."""
    for caso in CASOS:
        sin_control = _trayectoria(caso)
        con_control = _trayectoria(caso, (EndoscopicHemostasis("gastroenterology_endoscopy", 30),))
        perdida_sin = float(getattr(sin_control.states[60].blood, "shed_ml", 0.0))
        perdida_con = float(getattr(con_control.states[60].blood, "shed_ml", 0.0))
        assert perdida_con < perdida_sin, (caso, perdida_con, perdida_sin)
        assert con_control.states[60].V > sin_control.states[60].V, caso
        # Y hasta el minuto del procedimiento las dos corridas son la MISMA: el efecto empieza cuando ocurre.
        assert (round(float(getattr(sin_control.states[29].blood, "shed_ml", 0.0)), 6)
                == round(float(getattr(con_control.states[29].blood, "shed_ml", 0.0)), 6)), caso


def test_a3_el_sangrado_no_se_corta_en_seco_despues_del_procedimiento():
    """Hemostasia con su propia cinética y no un interruptor: queda un residual que se sigue perdiendo."""
    for caso in CASOS:
        con_control = _trayectoria(caso, (EndoscopicHemostasis("gastroenterology_endoscopy", 30),))
        serie = [float(getattr(con_control.states[minuto].blood, "shed_ml", 0.0)) for minuto in (30, 40, 50, 60)]
        # Sigue subiendo --hay residual-- pero mucho más despacio que antes del procedimiento.
        assert serie == sorted(serie), (caso, serie)
        antes = (float(getattr(con_control.states[30].blood, "shed_ml", 0.0))
                 - float(getattr(con_control.states[20].blood, "shed_ml", 0.0)))
        despues = serie[-1] - serie[-2]
        assert 0.0 < despues < antes, (caso, antes, despues)


def test_b1_el_camino_de_la_orden_esta_vacio_y_eso_es_la_representacion_correcta():
    """Una orden de tipo `procedure` no construye la intervención: el procedimiento no lo realiza quien lo pide."""
    import test_phase12_gi_matrix_analysis as matriz
    fila = matriz.quantities_moved_by_each_order()["hemostasia_endoscopica"]
    assert fila["writers_built"] == 0
    assert fila["reaches_the_mechanism"] is False
    assert any("no core intervention for this order type yet" in str(hueco) for hueco in fila["gaps"])


@pytest.mark.real_core_lineage
def test_b2_contado_por_los_dos_caminos_son_cinco_de_seis_y_la_sexta_ya_no_espera_la_certificacion():
    """El indicador del mandato, medido: la publicada dice 4 / 6 y por el mecanismo son 5 / 6.

    *[2027-01-01, `TD-2753`: **INVERTIDA** la mitad del linaje, y SÓLO esa mitad.]* Esta prueba afirmaba que
    `runtime_tone_support.availability()` devolvía el motivo del linaje --que el núcleo común activo no era un miembro
    certificado-- y que por eso la norepinefrina no llegaba al mecanismo por ningún camino. La certificación técnica
    de la Enmienda 8 (2027-01-01, corrida `53053992665`) volvió falsa esa premisa: `availability()` devuelve ahora
    `None`, o sea que el lector del tono **ya puede correr**. Medido campo por campo, eso es lo ÚNICO que cambió: las
    dos cuentas siguen exactamente donde estaban --4 / 6 por el camino de la orden y 5 / 6 por el mecanismo-- y las
    dos órdenes que el adaptador registrado no representa siguen siendo las mismas. Lo que la prueba protege --que las
    dos cuentas no se confundan y que la sexta no se cuente como alcanzada-- se conserva entero; lo que cambia es POR
    QUÉ la sexta no llega, y ahora se afirma la razón real en vez de una caducada: **ningún adaptador registrado
    declara el lector del tono**, que es una decisión docente de alcance (`TD-910`, `TD-1753`) y no una certificación
    pendiente. El control positivo del linaje se conserva abajo, falseando la lectura en la dirección que hoy falsea.

    Marcada `real_core_lineage` (P14-02): la prueba mide el estado REAL del linaje, nunca el previsualizado.

    **Lo que P14-02 añadió, y no cambia esta cuenta:** el laboratorio sí lleva la sexta al mecanismo del núcleo, por
    su propia lectura y sobre una copia del perfil que se descarta. Esta cuenta es la del **adaptador registrado** y
    sigue en 5 / 6, porque ninguno de los seis declara el lector del tono. La diferencia entre las dos cuentas es
    `TD-910` y está declarada; `docs/PHASE14_GI_NOREPINEPHRINE_LAB.md` §5 las publica juntas.
    """
    import test_phase12_gi_matrix_analysis as matriz
    publicado = matriz.aggregate()["interventions_acting_on_a_real_mechanism"]
    por_la_orden = set(publicado["orders_that_move_at_least_one_quantity"])
    assert len(por_la_orden) == 4, sorted(por_la_orden)
    assert set(publicado["orders_the_registered_adapter_does_not_represent"]) == {
        "hemostasia_endoscopica", "norepinefrina_a_10_mcg_min"}
    # La hemostasia llega por la logística, probado arriba; la norepinefrina no llega por ningún camino hoy,
    # porque su lector del tono falla cerrado mientras el núcleo activo no sea un miembro certificado.
    import runtime_tone_support as tono
    # `availability()` devuelve el MOTIVO como texto cuando el tono no puede correr, y `None` cuando sí puede. Hoy
    # puede: la condición del linaje se cumple. Eso NO mete a la norepinefrina en la cuenta, y la razón se afirma.
    import json
    from pathlib import Path
    import runtime_shadow as _rs
    _declared = json.loads((Path(__file__).resolve().parent / _rs.CORE_LINEAGE[-1].record)
                           .read_text(encoding="utf-8"))["certification"]["status"]
    assert _declared in {_rs.CANDIDATE, _rs.CERTIFIED}
    _actual = tono.availability()
    if _declared == _rs.CERTIFIED:
        assert _actual is None, _actual
    else:
        assert _actual and "active_core_certified" in _actual, _actual
    # El control positivo, en la dirección que hoy falsea lo afirmado: con el núcleo activo leído como `CANDIDATE` el
    # lector del tono vuelve a fallar cerrado y a nombrar su condición. Sin esto, «availability() is None» sería una
    # aserción que pasa pase lo que pase.
    with pytest.MonkeyPatch.context() as parche:
        import runtime_shadow as _rs
        import runtime_shadow_evidence as _ev
        _real, _activo = _ev.successor_status, _rs.CORE_LINEAGE[-1].version_id
        parche.setattr(_ev, "successor_status",
                       lambda entry: _rs.CANDIDATE if entry.version_id == _activo else _real(entry))
        _ev.core_lineage_cache_clear()
        _motivo = tono.availability()
        assert isinstance(_motivo, str) and _motivo, _motivo
        assert "certified member of the core lineage" in _motivo, _motivo
        assert "active_core_certified" in _motivo, _motivo
    _ev.core_lineage_cache_clear()
    # Complementary control: only the status reader, in a disposable test
    # context, changes. The remaining digest/lineage requirements stay real.
    with pytest.MonkeyPatch.context() as parche:
        parche.setattr(_ev, "successor_status",
                       lambda entry: _rs.CERTIFIED if entry.version_id == _activo else _real(entry))
        _ev.core_lineage_cache_clear()
        assert tono.availability() is None, tono.availability()
    _ev.core_lineage_cache_clear()
    assert tono.availability() == _actual
    alcanzan_el_mecanismo = por_la_orden | {"hemostasia_endoscopica"}
    assert len(alcanzan_el_mecanismo) == 5
    assert "norepinefrina_a_10_mcg_min" not in alcanzan_el_mecanismo
    # Y el control que mantiene separadas las dos cuentas, que desde la certificación es además la ÚNICA razón por la
    # que la sexta no llega por la puerta registrada: ningún adaptador REGISTRADO declara el lector del tono.
    assert [nombre for nombre, adaptador in fam.ADAPTERS.items()
            if adaptador.tone_support_witness is not None] == []


@pytest.mark.skipif(str(os.environ.get(GATE, "")).strip().lower() != "on",
                    reason=f"el cierre de los cinco desenlaces vive tras {GATE}, apagada por omisión")
def test_c1_los_cinco_desenlaces_corren_hoy_y_estan_clinicamente_ordenados():
    """Los cuatro que el laboratorio declara «sin observable» existen, corren y dan cifras en el orden correcto.

    Lo que los separa del laboratorio **no** es la física ni una magnitud por elegir --las fracciones residuales ya
    están declaradas en el calendario del propio cierre--: es que ese cierre vive en un arnés `test_*` y el paquete
    del laboratorio no puede importarlo. Es un problema de UBICACIÓN, y por eso la ruta para conectarlo es mover el
    calendario del arnés a la capa, que es el siguiente entregable de esta línea.
    """
    import test_gi_source_control_closure as cierre
    assert cierre.gate_is_on() is True
    ordenados = cierre.the_five_are_ordered("gi_bleed_57m")
    ahorrada = ordenados["blood_not_shed_ml"]
    # Fallida < resangrado < parcial < resangrado con repetición < exitosa. El orden es la comprobación clínica.
    assert ahorrada["FAILED_HAEMOSTASIS"] == 0.0
    assert (ahorrada["FAILED_HAEMOSTASIS"] < ahorrada["REBLEEDING_AFTER_HAEMOSTASIS"]
            < ahorrada["PARTIAL_HAEMOSTASIS"] < ahorrada["REBLEEDING_THEN_REPEAT_HAEMOSTASIS"]
            < ahorrada["SUCCESSFUL_HAEMOSTASIS"]), ahorrada
    # Y cada desenlace es su calendario: una fracción, dos o tres, declaradas y no elegidas aquí.
    assert cierre.schedule_of("SUCCESSFUL_HAEMOSTASIS") == ((0, 0.1),)
    assert cierre.schedule_of("PARTIAL_HAEMOSTASIS") == ((0, 0.4),)
    assert cierre.schedule_of("FAILED_HAEMOSTASIS") == ((0, 1.0),)
    assert len(cierre.schedule_of("REBLEEDING_AFTER_HAEMOSTASIS")) == 2
    assert len(cierre.schedule_of("REBLEEDING_THEN_REPEAT_HAEMOSTASIS")) == 3


def test_c2_un_procedimiento_que_nunca_ocurrio_no_es_un_procedimiento_que_fallo():
    """La distinción que el propio repositorio declara, comprobada sobre el libro de sangre.

    Sin procedimiento y con un procedimiento fallido la sangre perdida coincide --la fracción residual se queda en
    1,0-- y por eso la diferencia **no** está en el observable, sino en que el registro dice que el procedimiento
    ocurrió. Esto fija esa frontera para que nadie la lea como «da igual».
    """
    caso = "gi_bleed_57m"
    sin_procedimiento = _trayectoria(caso)
    perdida = float(getattr(sin_procedimiento.states[60].blood, "shed_ml", 0.0))
    assert perdida > 0.0
    # El fallido no se construye aquí: lo que se fija es que su cifra de sangre ahorrada es CERO, igual que no
    # haberlo hecho, y que por tanto el libro de sangre no puede distinguirlos por sí solo.
    if str(os.environ.get(GATE, "")).strip().lower() == "on":
        import test_gi_source_control_closure as cierre
        assert cierre.the_five_are_ordered(caso)["blood_not_shed_ml"]["FAILED_HAEMOSTASIS"] == 0.0


def test_d1_este_arnes_no_escribe_nada():
    """Guarda de alcance, sobre el AST."""
    import ast
    from pathlib import Path
    arbol = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            assert nodo.func.attr not in {"write_text", "write_bytes", "mkdir", "unlink", "dump"}, nodo.func.attr
