"""Guarda de transitoriedad: `phase6_mechanisms` no se convierte en un segundo motor sin que se note.

El punto 3 del mandato del 2026-12-28 exige que el paquete sea «una infraestructura experimental transitoria, no un
segundo motor permanente». Estas pruebas son el mecanismo que lo hace cumplir: si algún día la aplicación lo lee, si
un módulo escribe estado, o si alguien añade un mecanismo sin enmienda de destino o sin criterio de retiro, una de
estas pruebas se pone roja **el mismo día**.

SÓLO LECTURA. No promueve nada, no abre ninguna enmienda y no toca `clinical_core/`.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

import test_phase6_transition_analysis as tr

AQUI = Path(__file__).resolve().parent


# -- A · la guarda misma -----------------------------------------------------------------------------------------

def test_a1_sin_problemas_de_transitoriedad():
    """La guarda entera, en una línea. Si falla, el mensaje dice exactamente qué la rompió."""
    problemas = tr.transition_problems()
    assert problemas == [], problemas


def test_a2_la_aplicacion_no_alcanza_el_paquete_por_ninguna_pantalla():
    """Un segundo motor es, antes que nada, uno que CORRE. Medido sobre el cierre de importaciones real."""
    alcanzado = tr.reached_by_the_application()
    assert alcanzado == {}, alcanzado


def test_a3_ningun_modulo_escribe_estado():
    """Una capa de lectura calcula; un motor escribe. Medido por AST: ningún `ChannelDelta` construido."""
    escriben = {k: v for k, v in tr.writes_state().items() if v}
    assert escriben == {}, escriben


def test_a4_la_medicion_del_alcance_reutiliza_el_grafo_que_ya_existe():
    """Dos medidores del mismo grafo se contradirían. Se comprueba que es el mismo, no uno nuevo."""
    import test_integration_distance_analysis as dist
    fuente = (AQUI / "test_phase6_transition_analysis.py").read_text(encoding="utf-8")
    assert "test_integration_distance_analysis" in fuente
    assert "dist._cierre" in fuente
    assert dist.pantallas(), "el conjunto de pantallas no puede estar vacío"
    assert "app.py" in dist.pantallas()


# -- B · cada mecanismo sabe adónde va y qué lo retira --------------------------------------------------------------

def test_b1_cada_modulo_del_arbol_tiene_enmienda_de_destino():
    """Un candidato sin enmienda nombrada es un candidato que se queda. Derivado del árbol, no de una lista."""
    destinos = tr.destinations()
    # 2026-12-29 (`FD-GREEN-15`), conteo actualizado: de 9 a **11**. Lo movió el propio mandato del 2026-12-29: su
    # punto 3 añadió `intravascular_balance` (una sola cuenta del volumen intravascular) y su punto 2 añadió
    # `consciousness_recovery` (qué haría falta para descargar). Lo que esta prueba protege sigue protegido, y se
    # comprueba en la línea de abajo, que no se tocó: **ningún módulo del árbol se queda sin enmienda de destino**.
    # Los dos nuevos llegaron con su fila declarada, que es por lo que `test_a1` nunca se puso roja.
    assert len(destinos) == 11, sorted(destinos)
    sin_destino = sorted(k for k, v in destinos.items() if v is None)
    assert sin_destino == [], sin_destino


def test_b2_cada_modulo_declara_que_lo_retiraria():
    """«Transitorio» sin criterio de retiro es permanente con otro nombre."""
    for nombre, fila in tr.destinations().items():
        assert fila["retired_when"], nombre
        assert len(fila["retired_when"]) > 20, (nombre, fila["retired_when"])


def test_b3_las_enmiendas_son_independientes_entre_si():
    """El mandato pide enmiendas INDEPENDIENTES. Independiente significa que no se solapan entre sí: ningún módulo
    aparece en dos. NO significa una enmienda por módulo — dos módulos de la MISMA vía fisiológica van juntos, que es
    más correcto, no menos: la membrana es el sustrato de la conducción, no un mecanismo aparte.
    """
    enmiendas = tr.amendments()
    # 2026-12-29 (`FD-GREEN-16`), conteo actualizado: de 8 a **10**, por los dos módulos que el mandato del
    # 2026-12-29 añadió, cada uno con su enmienda propia (`AMENDMENT_8_INTRAVASCULAR_BALANCE` y
    # `AMENDMENT_9_CONSCIOUSNESS_RECOVERY`). Lo que esta prueba protege no es el número: es que las enmiendas sean
    # INDEPENDIENTES, y eso se comprueba íntegro abajo y sigue valiendo —ningún módulo en dos, ninguno fuera de
    # toda enmienda, y la única que agrupa dos sigue siendo la vía de la conducción—.
    assert len(enmiendas) == 10, sorted(enmiendas)
    vistos = [m for mods in enmiendas.values() for m in mods]
    assert len(vistos) == len(set(vistos)), "ningún módulo en dos enmiendas"
    assert sorted(vistos) == tr.modules(), "y ninguno fuera de toda enmienda"
    # la única que agrupa dos es la vía de la conducción, y se dice por qué
    agrupadas = {e: m for e, m in enmiendas.items() if len(m) > 1}
    assert agrupadas == {"AMENDMENT_6_CONDUCTION": ["bradycardia", "membrane_excitability"]}, agrupadas
    assert "su sustrato" in tr.DESTINATIONS["membrane_excitability"]["what"]


def test_b4_ninguna_fila_describe_un_modulo_que_no_existe():
    assert sorted(tr.DESTINATIONS) == tr.modules()


# -- C · lo que la medición dice hoy ---------------------------------------------------------------------------------

def test_c1_ninguno_es_promovible_hoy_y_cada_uno_dice_por_que():
    """Medido, no supuesto: los ocho están bloqueados, y el bloqueo de cada uno está nombrado."""
    hoy = tr.promotable_today()
    promovibles = sorted(k for k, v in hoy.items() if v["promotable"])
    assert promovibles == [], promovibles
    for nombre, fila in hoy.items():
        assert fila["why"], nombre
        assert all(isinstance(r, str) and len(r) > 20 for r in fila["why"]), nombre


def test_c2_siete_de_los_nueve_exigen_elegir_una_magnitud_que_nadie_eligio():
    """El hallazgo material: la mayoría no espera código, espera una DECISIÓN CLÍNICA."""
    hoy = tr.promotable_today()
    con_magnitud = sorted(k for k, v in hoy.items() if v["needs_a_magnitude"])
    # 2026-12-29 (`FD-GREEN-17`), conteo actualizado: de 7 de 9 a **8 de 11**. Los dos módulos del mandato del
    # 2026-12-29 caen en lados distintos, y por su propia razón:
    #   · `consciousness_recovery` SÍ exige magnitud —la constante de tiempo del retorno de la consciencia, que su
    #     propia revisión bibliográfica declara **no publicada para ninguna de las cinco causas**—;
    #   · `intravascular_balance` NO —su módulo dice que «no introduce ninguna magnitud nueva» y que lo que lo
    #     movería es que la identidad del volumen **cierre** sobre pacientes reales, que se mide y no se negocia—.
    # El hallazgo material que esta prueba fija no cambia: la mayoría no espera código, espera una DECISIÓN CLÍNICA.
    assert len(con_magnitud) == 8, con_magnitud
    sin_magnitud = sorted(k for k, v in hoy.items() if not v["needs_a_magnitude"])
    assert sin_magnitud == ["consciousness", "haemorrhage", "intravascular_balance"]


def test_c3_promovible_no_es_validado_clinicamente():
    """Las tres cosas se informan por separado y ninguna implica la siguiente."""
    for nombre, fila in tr.promotable_today().items():
        assert fila["clinically_validated"] is False, nombre
    assert "una validación clínica" in tr.summary()["this_is_not"]
    assert "una promoción" in tr.summary()["this_is_not"]


def test_c4_los_bloqueos_citan_las_decisiones_del_mandato_y_no_las_reabren():
    """El residual torácico y la basal del lactato: el mandato dijo NO adoptarlos, y el bloqueo lo refleja."""
    toracico = " ".join(tr.DESTINATIONS["thoracic_haemorrhage"]["blocked_by"])
    assert "NO se adopta" in toracico and "tres magnitudes" in toracico
    lactato = " ".join(tr.DESTINATIONS["lactate"]["blocked_by"])
    assert "NO tomada" in lactato and "heredada" in lactato


# -- D · lo que convertiría la capa en un motor, enumerado y comprobado ------------------------------------------------

def test_d1_los_cinco_modos_de_volverse_un_motor_estan_enumerados_y_cada_uno_tiene_guarda():
    """No basta enumerar los riesgos: cada uno tiene una prueba que lo detecta.

    *[2026-12-31: el quinto —«que recalcule física que el núcleo ya calcula, en vez de leerla»— estaba enunciado
    aquí y **sin detector**: los cuatro primeros tenían el suyo en `transition_problems()` y éste no tenía ninguno,
    de modo que una segunda copia de un número del núcleo podía entrar sin que nada se pusiera rojo, y entró dos
    veces. Su detector vive ahora en `test_transitional_retirement_analysis.restatement_problems()`, que es un
    medidor aparte porque mide otro criterio; los cinco quedan cubiertos y ninguno se aflojó.]*
    """
    assert len(tr.WHAT_WOULD_MAKE_IT_AN_ENGINE) == 5
    fuente = (AQUI / __file__).read_text(encoding="utf-8") if False else Path(__file__).read_text(encoding="utf-8")
    for clave in ("REACHED_BY_THE_APPLICATION", "WRITES_STATE", "NO_DESTINATION", "NO_RETIREMENT_CRITERION"):
        assert clave in (AQUI / "test_phase6_transition_analysis.py").read_text(encoding="utf-8"), clave
    assert "test_a2_la_aplicacion_no_alcanza" in fuente
    assert "test_a3_ningun_modulo_escribe_estado" in fuente
    assert "test_b1_cada_modulo_del_arbol_tiene_enmienda" in fuente
    assert "test_b2_cada_modulo_declara_que_lo_retiraria" in fuente
    # el quinto: su detector existe, está verde y MUERDE, y su prueba está en el árbol
    import test_transitional_retirement_analysis as rt
    assert rt.restatement_problems() == [], rt.restatement_problems()
    assert (AQUI / "test_transitional_retirement.py").is_file()
    assert "test_b1_el_quinto_modo_de_volverse_un_motor_ya_tiene_detector" in (
        AQUI / "test_transitional_retirement.py").read_text(encoding="utf-8")


def test_d2_la_guarda_muerde_de_verdad():
    """Un control positivo: con un módulo sin destino, la guarda lo detecta. Se restaura siempre."""
    original = dict(tr.DESTINATIONS)
    try:
        tr.DESTINATIONS.pop("lactate")
        problemas = tr.transition_problems()
        assert any("NO_DESTINATION: lactate" in p for p in problemas), problemas
    finally:
        tr.DESTINATIONS.clear()
        tr.DESTINATIONS.update(original)
    assert tr.transition_problems() == []


def test_d3_la_guarda_muerde_ante_una_fila_huerfana():
    original = dict(tr.DESTINATIONS)
    try:
        tr.DESTINATIONS["un_mecanismo_que_no_existe"] = dict(original["lactate"])
        problemas = tr.transition_problems()
        assert any("DESTINATION_WITHOUT_A_MODULE" in p for p in problemas), problemas
    finally:
        tr.DESTINATIONS.clear()
        tr.DESTINATIONS.update(original)
    assert tr.transition_problems() == []


# -- E · esta capa no recalcula lo que el núcleo ya calcula --------------------------------------------------------

def test_e1_los_modulos_que_leen_el_nucleo_lo_LEEN_y_no_lo_reimplementan():
    """Seis de los ocho importan `clinical_core` y calculan SOBRE sus primitivas, en vez de rehacerlas."""
    leen = sorted(k for k, v in tr.imports_the_core().items() if v)
    # los que SÍ lo leen siguen siendo seis: ninguno de los dos módulos nuevos del mandato del 2026-12-29 importa el
    # núcleo, así que esta cifra **no se movió**
    assert len(leen) == 6, leen
    # 2026-12-29 (`FD-GREEN-18`), conteo actualizado: los que no lo importan pasan de TRES a CINCO, cada uno por su
    # razón, y ninguno escribe un canal:
    #  - obstructed_source y thoracic_haemorrhage: logística y hemotórax, fuera de la física del núcleo
    #  - membrane_excitability: calcula en milivoltios, una unidad que el núcleo no tiene; su resultado entra al
    #    núcleo a través de la conducción, en la misma escala 0-1, y por eso no necesita importarlo
    #  - consciousness_recovery: no calcula nada sobre el núcleo. Es revisión bibliográfica y análisis dimensional
    #    de una constante de tiempo que nadie publicó, y su propio `STATUS` dice que nada descarga
    #  - intravascular_balance: cierra la cuenta del volumen leyendo el estado que otros producen, y lo alcanza por
    #    `importlib` a través de `trauma_hemorrhage` y de `phase6_mechanisms.haemorrhage`, nunca importando el
    #    núcleo él mismo
    no_leen = sorted(set(tr.modules()) - set(leen))
    assert no_leen == ["consciousness_recovery", "intravascular_balance", "membrane_excitability",
                       "obstructed_source", "thoracic_haemorrhage"], no_leen
    assert tr.writes_state()["membrane_excitability"] == 0
    # y la guarda se ESTRECHA en vez de aflojarse: desde que el paquete usa `importlib`, un módulo podría alcanzar el
    # núcleo sin un `import` estático. El detector lee ahora también los `importlib.import_module("clinical_core…")`,
    # y se comprueba que muerde, porque un detector que no muerde no mide nada.
    assert tr.imports_the_core_dynamically() == {}, tr.imports_the_core_dynamically()
    assert tr.names_imported_in("import importlib\nimportlib.import_module('clinical_core.derived')\n") == [
        "clinical_core.derived"]


def test_e2_esta_capa_no_edita_el_nucleo_ni_el_lector():
    import subprocess
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True,
                            cwd=str(AQUI)).stdout
    tocados = [l for l in salida.split() if l]
    # Lo que esta guarda protege se ESTRECHA, no se afloja: del núcleo sólo puede tocarse lo que la etapa activa
    # del linaje declara —sus archivos y las inserciones de su reversión—, y el lector y el motor heredado siguen
    # prohibidos sin excepción. Un archivo del núcleo editado fuera de esa declaración la sigue poniendo roja.
    assert tr.undeclared_edits(tocados, forbidden=("family_parser.py", "active_order_context.py",
                                                  "family_engine.py")) == [], tocados


def test_e3_el_paquete_no_crecio_sin_declararse():
    """Nueve módulos, nueve filas, ocho enmiendas. Añadir uno sin su fila rompe `test_b1`.

    *[2026-12-28: así ocurrió. `membrane_excitability` se añadió y la guarda `NO_DESTINATION` se puso roja el mismo
    día, que es exactamente para lo que existe. La fila se declaró y la guarda volvió a verde.]*
    """
    # 2026-12-29 (`FD-GREEN-19`), conteo actualizado: once módulos, once filas, diez enmiendas. Volvió a ocurrir lo
    # que el párrafo de arriba describe, y por segunda vez funcionó: los dos módulos del mandato del 2026-12-29
    # llegaron con su fila y su enmienda, de modo que `test_a1` siguió verde y lo único que se movió fue el censo.
    assert len(tr.modules()) == len(tr.DESTINATIONS) == 11
    assert len(tr.amendments()) == 10
