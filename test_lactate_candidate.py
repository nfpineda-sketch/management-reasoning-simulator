"""El candidato de lactato, medido sobre la matriz de intervenciones del mandato (`TD-548`).

Sólo lectura del núcleo: cada escenario se corre con los contribuyentes **que el propio núcleo publica**
(`Crystalloid`, `PackedRedCells`, `EndoscopicHemostasis`) y los parámetros que el adaptador heredado ya usa. No se
edita `clinical_core/`, no se elige ninguna magnitud, no se calibra nada contra el motor heredado y no se cablea
ninguna pantalla.
"""

from __future__ import annotations

import pytest

import test_lactate_candidate_analysis as lc
import test_mechanism_matrix_analysis as mm
from clinical_core import integration as ig
from clinical_core import legacy_adapter as la
from clinical_core.interventions.fluids import Crystalloid, PackedRedCells
from clinical_core.logistics import EndoscopicHemostasis

CASO = "gi_bleed_57m"
HORIZONTE = 240


def _sangre(ident: str, minuto: int, unidades: float) -> PackedRedCells:
    """Una unidad con los mismos valores que usa el adaptador heredado; ninguno elegido aquí."""
    import family_engine
    return PackedRedCells(
        ident, minuto, unidades, None, 1 / 30.0,
        volume_ml_per_unit=la.LEGACY_LITERALS["blood_circulation_per_unit"][0] * la.LEGACY_ML_PER_CIRCULATION_UNIT,
        unit_hb_g_dl=la.PROVISIONAL_RED_CELL_UNIT_HB_G_DL)


def _cristaloide(ident: str, minuto: int, ml: float) -> Crystalloid:
    import family_engine
    gi = family_engine.GI_BLEED
    return Crystalloid(
        ident, minuto, ml, None, 100.0,
        effective_ml_per_ml=float(gi["crystalloid_per_ml"]) * la.LEGACY_ML_PER_CIRCULATION_UNIT,
        transient_share=float(gi["crystalloid_transient"]),
        leak_tau_min=float(gi["crystalloid_leak_tau_min"]))


#: La matriz que el mandato pide: sin tratamiento, cristaloides, transfusión, control de la fuente y combinaciones,
#: en versiones precoz, tardía e insuficiente.
ESCENARIOS = {
    "sin_tratamiento": (),
    "cristaloide_precoz": (lambda: _cristaloide("c", 10, 2000),),
    "cristaloide_insuficiente": (lambda: _cristaloide("c", 10, 500),),
    "sangre_precoz": (lambda: _sangre("s", 10, 2),),
    "sangre_tardia": (lambda: _sangre("s", 60, 4),),
    "sangre_muy_tardia": (lambda: _sangre("s", 120, 4),),
    "hemostasia_sola": (lambda: EndoscopicHemostasis("h", 20),),
    "cristaloide_y_hemostasia": (lambda: _cristaloide("c", 10, 2000), lambda: EndoscopicHemostasis("h", 20)),
    "sangre_y_hemostasia": (lambda: _sangre("s", 10, 2), lambda: EndoscopicHemostasis("h", 20)),
}

#: Los que **no** se recuperan, medido. Son los que no reponen contenido.
NO_RECUPERAN = ("sin_tratamiento", "cristaloide_precoz", "cristaloide_insuficiente",
                "hemostasia_sola", "cristaloide_y_hemostasia")

#: Los que sí, todos con transfusión.
RECUPERAN = ("sangre_precoz", "sangre_tardia", "sangre_muy_tardia", "sangre_y_hemostasia")


@pytest.fixture(scope="module")
def cursos():
    runner = mm._open("gi_bleed", CASO)
    salida = {}
    for nombre, fabricas in ESCENARIOS.items():
        extras = tuple(fabrica() for fabrica in fabricas)
        trayectoria = ig.run(runner.anchors, tuple(list(runner.contributors()) + list(extras)),
                             HORIZONTE, runner.profile)
        salida[nombre] = lc.curso_de(trayectoria.states, runner.anchors, runner.profile)
    return salida


# == A · las ocho cantidades están separadas y cada una declara su procedencia ====================================
def test_a1_son_ocho_y_cada_una_tiene_procedencia():
    assert len(lc.PROCEDENCIA) == 8
    assert set(lc.PROCEDENCIA.values()) == {lc.COMUN, lc.DEL_PACIENTE}


def test_a2_solo_una_es_del_paciente(cursos):
    """Las constantes comunes son el punto de partida: lo único que el caso declara es el exceso de llegada."""
    del_paciente = [k for k, v in lc.PROCEDENCIA.items() if v == lc.DEL_PACIENTE]
    assert del_paciente == ["exceso_de_llegada"]


def test_a3_la_concentracion_es_basal_mas_exceso(cursos):
    for curso in cursos.values():
        for m in curso.minutos:
            assert abs(m.concentracion - (m.basal + m.exceso)) < 1e-12


def test_a4_la_basal_es_la_misma_en_todos_los_escenarios(cursos):
    basales = {m.basal for curso in cursos.values() for m in curso.minutos}
    assert len(basales) == 1, basales


# == B · el volumen sin contenido no recupera ====================================================================
def test_b1_los_que_no_reponen_contenido_no_se_recuperan(cursos):
    for nombre in NO_RECUPERAN:
        assert not cursos[nombre].se_recupero, nombre
        assert cursos[nombre].desacople is None, nombre


def test_b2_el_cristaloide_toca_cero_y_lo_pierde(cursos):
    """Por eso la recuperación exige que el déficit **se quede** en cero: tocarlo una vez no es recuperarse."""
    curso = cursos["cristaloide_precoz"]
    assert any(m.deficit_de_entrega == 0.0 for m in curso.minutos if m.minuto > 0)
    assert not curso.se_recupero


def test_b3_la_hemostasia_sola_tampoco(cursos):
    """Detener la pérdida no repone lo perdido: el déficit nunca llega a quedarse en cero."""
    assert not cursos["hemostasia_sola"].se_recupero


def test_b4_pero_cada_una_frena_la_acumulacion(cursos):
    """No recuperar no es no servir: las cuatro bajan el pico contra no hacer nada."""
    sin = cursos["sin_tratamiento"].pico.exceso
    for nombre in ("cristaloide_precoz", "cristaloide_insuficiente", "hemostasia_sola", "cristaloide_y_hemostasia"):
        assert cursos[nombre].pico.exceso < sin, (nombre, cursos[nombre].pico.exceso, sin)


def test_b5_y_mas_cristaloide_frena_mas_que_menos(cursos):
    assert cursos["cristaloide_precoz"].pico.exceso < cursos["cristaloide_insuficiente"].pico.exceso


# == C · la transfusión recupera, y el lactato baja como consecuencia ============================================
def test_c1_los_cuatro_con_transfusion_se_recuperan(cursos):
    for nombre in RECUPERAN:
        assert cursos[nombre].se_recupero, nombre
        assert cursos[nombre].recuperacion_metabolica is not None, nombre


def test_c2_ninguna_regla_dice_que_el_lactato_baje(cursos):
    """Baja porque la deuda se salda y entonces el aclaramiento supera a la producción, no porque se transfunda."""
    for nombre in RECUPERAN:
        curso = cursos[nombre]
        ultimo = curso.minutos[-1]
        assert ultimo.aclaramiento >= ultimo.produccion, nombre
        assert ultimo.exceso < curso.pico.exceso, nombre


def test_c3_la_deuda_se_salda_y_sin_transfusion_no(cursos):
    """Con transfusión la deuda **baja desde su pico**; sin ella el curso termina en su deuda más alta.

    No se exige que el saldo llegue a cero dentro del horizonte: `sangre_muy_tardia` se trata en el minuto 120 y a
    los 240 aún debe 4,82 con tau_D = 60 min. Lo que se mide es la **dirección**, no un umbral elegido.
    """
    for nombre in RECUPERAN:
        curso = cursos[nombre]
        pico = max(m.deuda for m in curso.minutos)
        assert curso.minutos[-1].deuda < pico, (nombre, curso.minutos[-1].deuda, pico)
    for nombre in NO_RECUPERAN:
        curso = cursos[nombre]
        assert curso.minutos[-1].deuda == max(m.deuda for m in curso.minutos), nombre


# == D · el pico llega DESPUÉS de la recuperación hemodinámica: el desacople ======================================
def test_d1_el_pico_de_lactato_llega_despues(cursos):
    for nombre in RECUPERAN:
        curso = cursos[nombre]
        assert curso.pico.minuto > curso.recuperacion_hemodinamica, (
            nombre, curso.pico.minuto, curso.recuperacion_hemodinamica)


def test_d2_el_desacople_es_de_decenas_de_minutos(cursos):
    for nombre in RECUPERAN:
        assert 20 <= cursos[nombre].desacople <= 90, (nombre, cursos[nombre].desacople)


def test_d3_tratar_mas_tarde_deja_un_pico_mas_alto(cursos):
    precoz, tardia, muy = (cursos[n].pico.exceso for n in ("sangre_precoz", "sangre_tardia", "sangre_muy_tardia"))
    assert precoz < tardia < muy, (precoz, tardia, muy)


def test_d4_y_retrasa_las_dos_recuperaciones(cursos):
    hemos = [cursos[n].recuperacion_hemodinamica for n in ("sangre_precoz", "sangre_tardia", "sangre_muy_tardia")]
    metas = [cursos[n].recuperacion_metabolica for n in ("sangre_precoz", "sangre_tardia", "sangre_muy_tardia")]
    assert hemos == sorted(hemos) and len(set(hemos)) == 3, hemos
    assert metas == sorted(metas) and len(set(metas)) == 3, metas


def test_d5_el_desacople_se_acorta_al_tratar_mas_tarde(cursos):
    """Medido, y es lo **contrario** de lo que uno esperaría: 55, 39 y 27 minutos. Se deja dicho como medición, no
    como propiedad deseada: la condición que se mide es «la producción ya no supera al aclaramiento», y con una deuda
    mayor el aclaramiento parte de un exceso mayor. **Es una conducta abierta a lectura clínica.**
    """
    desacoples = [cursos[n].desacople for n in ("sangre_precoz", "sangre_tardia", "sangre_muy_tardia")]
    assert desacoples == sorted(desacoples, reverse=True), desacoples


# == E · el lactato NO es una medida de éxito terapéutico ========================================================
def test_e1_sube_despues_de_que_la_hemodinamia_se_recupero(cursos):
    """Tratar bien y ver el número empeorar: ocurre en los cuatro cursos que se recuperan."""
    for nombre in RECUPERAN:
        assert lc.lo_que_no_demuestra(cursos[nombre])["sube_despues_de_recuperarse"], nombre


def test_e2_un_exceso_bajo_puede_convivir_con_un_paciente_sin_recuperar(cursos):
    """`cristaloide_y_hemostasia` deja el exceso casi plano y el paciente **no** se recupera: el número tranquiliza
    y el estado no lo justifica.
    """
    hechos = lc.lo_que_no_demuestra(cursos["cristaloide_y_hemostasia"])
    assert hechos["exceso_bajo_sin_recuperacion"]
    assert not cursos["cristaloide_y_hemostasia"].se_recupero


def test_e3_el_peor_deficit_no_es_el_peor_lactato(cursos):
    for nombre in RECUPERAN:
        assert lc.lo_que_no_demuestra(cursos[nombre])["el_peor_deficit_no_es_el_peor_lactato"], nombre


# == F · lo que este candidato NO hace ===========================================================================
def test_f1_no_se_edito_el_nucleo():
    import subprocess
    sucio = subprocess.run(["git", "status", "--porcelain", "clinical_core/"],
                           capture_output=True, text=True, check=True).stdout
    assert sucio.strip() == "", sucio


def test_f2_no_hay_ninguna_constante_fisiologica_propia():
    """Ninguna ganancia ni constante de tiempo se declara aquí: todas se leen del perfil del núcleo.

    Los únicos números del módulo son los extremos de la región **medida** y sus tres testigos, que no son
    constantes del mecanismo sino material de decisión docente, y el 0,5 del umbral de lectura de
    `lo_que_no_demuestra`, que describe un curso y no mueve ninguna física.
    """
    import ast
    import pathlib
    arbol = ast.parse((pathlib.Path(__file__).parent / "test_lactate_candidate_analysis.py").read_text(encoding="utf-8"))
    nombres = {n.id for nodo in arbol.body if isinstance(nodo, ast.Assign)
               for n in nodo.targets if isinstance(n, ast.Name)}
    assert nombres == {"COMUN", "DEL_PACIENTE", "PROCEDENCIA", "REGION_FRACCION_ACLARABLE", "TESTIGOS",
                       "DECLARADO_HOY", "ESTADO_DE_LA_REGION"}, nombres
    for sospechoso in ("tau", "_gain", "ganancia"):
        assert not any(sospechoso in n.lower() for n in nombres), sospechoso


def test_f3_no_se_calibro_contra_el_motor_heredado(cursos):
    """Los números del núcleo y los de la sala son de escalas distintas y este candidato no los acerca: el exceso de
    llegada del núcleo en este caso es **0,000** y el de la sala 4,40 (`TD-545`, `TD-546`).
    """
    assert cursos["sin_tratamiento"].minutos[0].exceso == 0.0


def test_f4_ninguna_pantalla_lo_lee():
    """Ninguna pantalla lo lee: lo que lo nombra son **arneses**, y ninguno de ellos es la aplicación.

    *[2026-12-28: la guarda comparaba contra una lista literal de dos nombres y se rompió cuando otros dos arneses
    —`test_phase6_lactate.py`, que lo reutiliza, y `test_verification_blocks_analysis.py`, que lo cuenta entre los
    bloques obligatorios— empezaron a nombrarlo. Lo que la guarda protege no es que sean dos archivos, sino que
    **ninguno sea la aplicación**: ahora comprueba exactamente eso, y comprueba además que el módulo siga existiendo,
    de modo que no se vuelva verde por desaparecer. Falla igual en la base; no es una regresión del cambio de hoy.]*
    """
    import pathlib
    raiz = pathlib.Path(__file__).parent
    uso = sorted(f.name for f in raiz.glob("*.py")
                 if "lactate_candidate" in f.read_text(encoding="utf-8"))
    assert uso, "si nadie lo nombra, la guarda se volvió verde por desaparición"
    for nombre in uso:
        assert nombre.startswith("test_"), f"{nombre} no es un arnés: una pantalla lo está leyendo"
    # y la aplicación, explícitamente, no lo nombra en ninguna de sus rutas
    for pantalla in ("app.py", "clinical_trace_view.py", "curricular_view.py", "gi_pilot_ui.py"):
        ruta = raiz / pantalla
        if ruta.exists():
            assert "lactate_candidate" not in ruta.read_text(encoding="utf-8"), pantalla


# == G · la fracción aclarable del lactato de llegada: la región, medida ==========================================
@pytest.fixture(scope="module")
def barrido():
    """Para cada caso y cada exceso declarado: la concentración al minuto 0 y al 240, sin tratar y transfundido."""
    salida = {}
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open("gi_bleed", caso)
        for exceso in (0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2):
            anclas = lc.con_exceso_declarado(runner.anchors, exceso)
            for etiqueta, extras in (("sin_tratar", ()), ("sangre_precoz", (_sangre("s", 10, 2),))):
                trayectoria = ig.run(anclas, tuple(list(runner.contributors()) + list(extras)), HORIZONTE,
                                     runner.profile)
                curso = lc.curso_de(trayectoria.states, anclas, runner.profile)
                salida[(caso, exceso, etiqueta)] = (curso.minutos[0].concentracion, curso.minutos[-1].concentracion)
    return salida


def test_g1_hoy_el_lactato_de_un_paciente_reanimado_no_baja_nunca(barrido):
    """Con lo que los dos casos declaran hoy (0,0), transfundir al minuto 10 deja la concentración **exactamente**
    en la cifra de llegada durante las cuatro horas. Ésta es la limitación, y está en la declaración del caso.
    """
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        inicio, fin = barrido[(caso, 0.0, "sangre_precoz")]
        assert fin >= inicio, (caso, inicio, fin)


def test_g2_la_region_medida_es_la_que_el_modulo_declara(barrido):
    """En `[0,4 ; 1,6]` las dos conductas son correctas a la vez: sin tratar sube y transfundido baja."""
    bajo, alto = lc.REGION_FRACCION_ACLARABLE
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        for exceso in (0.4, 0.8, 1.2, 1.6):
            assert bajo <= exceso <= alto
            i0, f0 = barrido[(caso, exceso, "sin_tratar")]
            i1, f1 = barrido[(caso, exceso, "sangre_precoz")]
            assert f0 > i0 + 1e-9, ("sin tratar debería subir", caso, exceso, i0, f0)
            assert f1 < i1 - 1e-9, ("transfundido debería bajar", caso, exceso, i1, f1)


def test_g3_por_encima_de_la_region_baja_sin_tratamiento(barrido):
    """Declarar demasiado exceso hace bajar el lactato de un sangrado **no tratado**: también está mal, y por eso
    la región tiene un techo medido y no sólo un piso.
    """
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        for exceso in (2.0, 2.4, 2.8, 3.2):
            i0, f0 = barrido[(caso, exceso, "sin_tratar")]
            assert f0 < i0 - 1e-9, (caso, exceso, i0, f0)


def test_g4_la_frontera_es_la_misma_en_los_dos_casos(barrido):
    """Pese a llegar con 4,40 y 3,40, la frontera cae entre 1,6 y 2,0 en ambos: la pone el **mecanismo común**, no
    el paciente. Es lo que hace defendible la región sin elegir un punto.
    """
    fronteras = {}
    for caso in ("gi_bleed_57m", "gi_bleed_72f"):
        sube = [e for e in (0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2)
                if barrido[(caso, e, "sin_tratar")][1] > barrido[(caso, e, "sin_tratar")][0] + 1e-9]
        fronteras[caso] = max(sube)
    assert len(set(fronteras.values())) == 1, fronteras
    assert set(fronteras.values()) == {lc.REGION_FRACCION_ACLARABLE[1]}, fronteras


def test_g5_las_cifras_de_llegada_no_se_tocan(barrido):
    """Cambiar la fracción aclarable **no** cambia con qué lactato llega el paciente: 4,40 y 3,40 en todo el
    barrido. Lo que se declara es qué parte de ese número es reversible, no el número.
    """
    for caso, esperado in (("gi_bleed_57m", 4.4), ("gi_bleed_72f", 3.4)):
        llegadas = {round(v[0], 6) for (c, _, _), v in barrido.items() if c == caso}
        assert llegadas == {round(esperado, 6)}, (caso, llegadas)


def test_g6_nada_elegido(barrido):
    assert lc.ESTADO_DE_LA_REGION.endswith("PENDING_FACULTY_DECISION")
    assert set(lc.TESTIGOS) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert lc.TESTIGOS["LOW"] == lc.REGION_FRACCION_ACLARABLE[0]
    assert lc.TESTIGOS["HIGH"] == lc.REGION_FRACCION_ACLARABLE[1]
    assert lc.DECLARADO_HOY == 0.0
