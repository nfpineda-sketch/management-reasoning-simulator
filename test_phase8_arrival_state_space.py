"""El espacio de llegada, fijado: el conteo, el costo, la invariancia sobre pacientes completos y lo que NO se abre.

Encargo de la Enmienda 8 del 2026-12-29. Este archivo **fija** lo que `test_phase8_arrival_state_space_analysis.py`
mide y lo que `phase8_chronotropic/arrival_space.py` implementa. No vuelve a medir la arquitectura de las ocho
cantidades: eso está en el par anterior y se **reutiliza**.

LA RESPUESTA QUE FIJA, y es la del punto 1 del encargo, con sus palabras: **no se logra reproducir los 124 /min sin
inventar magnitudes.** No por falta de recorrido —se recorren 2 501 combinaciones en cada uno de los tres puntos del
perfil, y la dimensión de la reserva queda cerrada por su supremo, no muestreada— sino porque el supremo del espacio
entero queda **11,5 /min por debajo** de la observada.

LO QUE ESTA ETAPA CONCLUYE, y es lo que el encargo llamaba el mejor resultado posible: **no hace falta abrir una
Enmienda 8.** La separación honesta entre el basal y la observada se consigue integrando lo que ya está
representado, y se **mide** que no cambia ni una milésima de ningún paciente; lo que falta no es un mecanismo, es una
**entrada de llegada**, y declararla es una decisión clínica, no arquitectónica.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

import test_phase8_arrival_state_space_analysis as an
from clinical_core import derived as dv
from clinical_core import tone_domain as patching
from phase8_chronotropic import architecture as arq
import test_gi_arrival_severity_survey as survey
from phase8_chronotropic import arrival_space as sp

ROOT = Path(__file__).resolve().parent
MODULE = ROOT / "phase8_chronotropic" / "arrival_space.py"
#: Los tres puntos **reales** del perfil del adaptador. `CENTER_REFERENCE` no es uno de ellos, y ése es el hallazgo
#: del bloque D.
REAL_POINTS = ("lower", "committed_default", "upper")


# -- A. la respuesta del punto 1, fijada en los tres puntos del perfil -----------------------------------------
@pytest.mark.parametrize("point", REAL_POINTS)
def test_a1_los_124_no_se_reproducen_en_ninguna_combinacion_y_en_ningun_punto(point):
    """**0 de 2 501**, y el veredicto no depende del punto del perfil.

    No depende porque la aritmética de la llegada sólo usa la respuesta cronotrópica (25 /min por unidad, ADOPTADA)
    y la ganancia de la deuda (1/120), y las dos son iguales en los tres puntos: lo que el punto mueve son las
    constantes de tiempo, que no entran en el minuto 0.
    """
    row = sp.sweep(an.ADAPTER, an.THE_CASE, point, tolerance_bpm=an.TOLERANCE)
    assert row["combinations"] == 2501
    assert row["within_tolerance"] == 0 and row["reaching_the_observed_rate"] == 0
    assert row["largest_supremum_bpm"] == pytest.approx(112.5)
    assert row["shortfall_of_the_largest_bpm"] == pytest.approx(11.5)


def test_a2_el_supremo_cierra_la_dimension_de_la_reserva_sin_muestrearla():
    """`RESERVA · atanh(I / RESERVA)` decrece en la reserva y tiende a I: ninguna reserva baja del piso.

    Se comprueba numéricamente sobre reservas crecientes, y que por debajo del incremento el objetivo es
    **inalcanzable con cualquier impulso**, que es la otra mitad de la dimensión 3.
    """
    anchors, profile = an.ADAPTER.anchors(an.THE_CASE, an.POINT), an.ADAPTER.profile(an.POINT)
    piso, previo = None, None
    for reserva in (45.0, 50.0, 60.0, 95.0, 400.0, 10_000.0):
        row = sp.required_drive(124.0, 80.0, reserva, anchors, profile)
        assert row["reachable"] is True
        assert row["drive"] >= row["drive_floor_over_every_reserve"]
        if previo is not None:
            assert row["drive"] < previo, "el impulso que hace falta decrece al crecer la reserva"
        previo, piso = row["drive"], row["drive_floor_over_every_reserve"]
    assert previo == pytest.approx(piso, abs=1e-3), "y tiende al piso"
    for reserva in (44.0, 20.0, 1.0):
        row = sp.required_drive(124.0, 80.0, reserva, anchors, profile)
        assert row["reachable"] is False and row["drive"] is None, reserva


def test_a3_el_unico_canal_vivo_esta_acotado_por_una_banda_de_la_propia_familia():
    """La deuda es el único canal que puede mover la llegada, y su banda es `CANDIDATE`, de la familia, no de aquí."""
    ceiling = sp.reachable_debt_ceiling(an.ADAPTER.profile(an.POINT))
    assert (ceiling["band_lower"], ceiling["band_upper"], ceiling["band_midpoint"]) == (0.0, 60.0, 20.0)
    assert ceiling["band_status"] == "CANDIDATE"
    assert ceiling["accrual_ceiling"] == pytest.approx(60.0), "con el tau comprometido, el mismo número que la banda"
    assert ceiling["accrual_ceiling_is_a_faculty_decision"] is True


# -- B. la invariancia sobre pacientes completos y con la enfermedad -------------------------------------------
@pytest.mark.parametrize("case", an.CASES)
@pytest.mark.parametrize("rule", (None,) + arq.BASELINE_RULES)
def test_b1_los_dos_pacientes_corren_identico_con_el_lector_de_la_capa_Y_CON_LA_HEMORRAGIA(case, rule):
    """La prueba de invariancia del punto 3, y lo que la hace distinta de la anterior: **lleva los escritores**.

    61 derivadas, 61 estados, el digesto y las nueve observables, fila por fila, con la hemorragia corriendo y con
    la regla sin declarar y con cada una de las dos declaradas. No cambia ni una milésima.
    """
    referencia = sp.disease_course(an.ADAPTER, case, an.POINT)
    parcheador, original = patching._Patcher(), dv.intrinsic_sinus_rate
    try:
        parcheador.setattr(dv, "intrinsic_sinus_rate", arq.core_reader_substitute(an.ADAPTER.profile(an.POINT),
                                                                                 rule=rule))
        candidato = sp.disease_course(an.ADAPTER, case, an.POINT)
    finally:
        parcheador.restore()
    assert dv.intrinsic_sinus_rate is original, "el parche de medición no se restauró"
    costo = sp.cost(referencia, candidato)
    assert costo["identical_everywhere"] is True
    assert costo["digests_match"] is True
    assert referencia["derived"] == candidato["derived"]
    assert referencia["states"] == candidato["states"]
    assert len(referencia["derived"]) == 61 and len(referencia["states"]) == 61


def test_b2_una_medicion_de_costo_sin_escritores_FALLA_CERRADO():
    """Porque medir un paciente sin su enfermedad no mide un paciente: mide un paciente detenido.

    Es la guarda que impide repetir el defecto de medición que esta etapa encontró.
    """
    with pytest.raises(Exception) as fallo:
        sp.disease_course(an.ADAPTER, an.THE_CASE, an.POINT, writers=())
    assert "escritores" in str(fallo.value)


def test_b3_con_la_enfermedad_puesta_el_nucleo_YA_sostiene_y_escala_la_compensacion():
    """La corrección material de esta etapa, fijada: la compensación no falta, está **referida a la llegada**."""
    row = sp.disease_course(an.ADAPTER, an.THE_CASE, an.POINT)
    assert row["writers"] == ("GIHaemorrhage",), "el escritor registrado de la familia, no uno sintético"
    assert row["series"]["pulse_rate_bpm"][0] == pytest.approx(124.0)
    assert row["series"]["pulse_rate_bpm"][60] == pytest.approx(129.449, abs=1e-3)
    assert row["drive"][60] > row["drive"][0] == 0.0
    assert an.ADAPTER.profile(an.POINT).sympathetic_per_pressure_deficit == 1.0, "el canal que la sostiene, ya vivo"


# -- C. el costo, fijado -------------------------------------------------------------------------------------
def test_c1_el_costo_de_comprar_la_frecuencia_es_lactato_y_respiracion_y_no_presion_ni_relleno():
    """Fijado desde la medición, sin volver a correrla."""
    an.test_c1_la_deuda_compra_la_frecuencia_con_lactato_y_frecuencia_respiratoria(
        {case: sp.disease_course(an.ADAPTER, case, an.POINT) for case in an.CASES})


def test_c2_el_deficit_de_volumen_no_llega_a_la_frecuencia_porque_el_nucleo_se_lo_prohibe():
    """No es un cero de este perfil: el dominio de la presión no puede leer la frecuencia, y el pulso no lee la
    precarga. La precarga entra por la presión, y en la llegada la presión está **anclada por el caso**."""
    from clinical_core import pressure_tone
    assert {"sympathetic_drive", "rate_bpm", "intrinsic_sinus_rate"} <= set(pressure_tone.FORBIDDEN)
    row = sp.volume_deficit_probe(an.ADAPTER, an.THE_CASE, an.POINT)
    for testigo in row["witnesses"]:
        assert testigo["arrival"]["pulse_rate_bpm"] == row["reference_arrival"]["pulse_rate_bpm"]
        assert testigo["arrival"]["sbp"] == row["reference_arrival"]["sbp"]


# -- D. el defecto de medición que esta etapa encontró --------------------------------------------------------
def test_d1_un_punto_de_perfil_desconocido_se_resuelve_EN_SILENCIO_al_rincon_superior():
    """**Defecto hallado, declarado y NO corregido aquí** (`TD` de esta etapa).

    `runtime_shadow_families._bundle_profile` devuelve el rincón **superior** para cualquier cadena que no sea
    `committed_default`, `midpoint` o `lower`: falla **abierto**, no cerrado. Un nombre mal escrito no produce un
    error, produce la esquina más lenta de la región. No se repara aquí porque es infraestructura compartida por las
    doce familias y por ramas de otros encargos; repararla es una decisión propia, con su propia medición.
    """
    perfil_superior = an.ADAPTER.profile("upper")
    for inventado in ("CENTER_REFERENCE", "esto_no_existe", "committed"):
        assert an.ADAPTER.profile(inventado) == perfil_superior, inventado
    assert perfil_superior.sympathetic_decay_tau_min == 15.0
    assert an.ADAPTER.profile("committed_default").sympathetic_decay_tau_min == 5.0


def test_d2_por_eso_la_constante_de_decaimiento_comprometida_es_5_y_15_es_el_extremo_de_su_banda():
    """La corrección de magnitud, con su evidencia: 15 es el extremo superior de una banda PROVISIONAL."""
    from clinical_core import calibration
    fila = calibration.REGISTRY["sympathetic_decay_tau_min"]
    assert (fila.lower, fila.midpoint, fila.upper) == (2.0, 5.0, 15.0)
    assert fila.status == calibration.CANDIDATE
    assert an.ADAPTER.profile(an.POINT).sympathetic_decay_tau_min == fila.midpoint
    # Y el valor por omisión de la precarga es el **punto medio** de SU banda de calibración (0,3 / 0,5 / 0,7) y a la
    # vez el **extremo superior** de la banda del caso del varón (0,2-0,5): las dos cosas son ciertas y la segunda es
    # la que importa para este paciente.
    precarga = calibration.REGISTRY["arrival_preload_fraction"]
    assert (precarga.lower, precarga.midpoint, precarga.upper) == (0.3, 0.5, 0.7)


# -- E. lo que esta etapa NO abre ni toca ---------------------------------------------------------------------
def test_e1_el_modulo_no_declara_NINGUNA_constante_fisiologica_propia():
    """Prueba de AST sobre la fuente: el módulo no declara **ningún** nombre numérico de módulo, ni uno.

    La tolerancia de conteo se **pasa** desde quien ya la declaraba (la encuesta de severidad de llegada) en vez de
    copiarse, y la cota de forma de los canales fraccionarios se **mide** llamando a `derived.baroreflex_signal` en
    MAP = 0 en vez de escribirse. La longitud de la medición se importa de `variants.MINUTES`.
    """
    arbol = ast.parse(MODULE.read_text(encoding="utf-8"))
    numeros = {}
    for nodo in arbol.body:
        if isinstance(nodo, (ast.Assign, ast.AnnAssign)):
            objetivos = nodo.targets if isinstance(nodo, ast.Assign) else [nodo.target]
            for objetivo in objetivos:
                if isinstance(objetivo, ast.Name) and isinstance(nodo.value, ast.Constant) \
                        and isinstance(nodo.value.value, (int, float)) and not isinstance(nodo.value.value, bool):
                    numeros[objetivo.id] = nodo.value.value
    assert numeros == {}, numeros
    assert sp.MINUTES == 60, "la longitud de la medición se importa de la capa, no se declara aquí"
    assert sp.TOLERANCE_IS_NOT_DECLARED_HERE == "test_gi_arrival_severity_survey.ARRIVAL_HR_TOLERANCE_BPM"
    assert an.TOLERANCE == 5.0, "y la que se usa es, literalmente, la de aquella encuesta"
    import inspect
    assert "tolerance_bpm" in inspect.signature(sp.sweep).parameters, "se pasa, no se declara"


def test_e2_el_candidato_que_se_esta_certificando_sigue_INTACTO():
    """Ni `clinical_core/` editado, ni una autoridad ampliada, ni una concesión re-ligada."""
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert not (ROOT / "clinical_core" / "arrival_space.py").exists()
    import subprocess
    cambiados = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=ROOT, capture_output=True,
                               text=True, check=True).stdout.split()
    tocados = [name for name in cambiados if name.startswith(("clinical_core/", "validation/", "docs/revision/"))
               or name in ("family_parser.py", "active_order_context.py", "runtime_pressure_grant.py")]
    assert tocados == [], tocados


def test_e3_nada_ejecutable_de_la_aplicacion_importa_esta_capa():
    """El paquete entero es de sólo desarrollo, y esta prueba lo comprueba por el mismo camino que el anterior."""
    import test_shadow_core_isolation as aislamiento
    assert "phase8_chronotropic" in aislamiento.DEVELOPMENT_ONLY_PACKAGES


# -- F. el itinerario de integración y el veredicto -----------------------------------------------------------
def test_f1_el_itinerario_tiene_las_SIETE_etapas_del_encargo_y_ninguna_pieza_pasa_de_la_segunda():
    """Siete etapas, en orden, cada una con su decisor, y tener una **no concede** la siguiente.

    El itinerario de cinco etapas de `itinerary.py` es el mismo camino con la integración, la activación controlada
    y la revisión clínica colapsadas en `IN_EFFECTIVE_USE`: aquí se separan porque son tres decisiones distintas con
    tres decisores distintos.
    """
    etapas = [nombre for nombre, _, _ in sp.INTEGRATION_ITINERARY]
    assert etapas == ["IMPLEMENTATION", "VERIFICATION", "CERTIFICATION", "INTEGRATION", "CONTROLLED_ACTIVATION",
                      "CLINICAL_REVIEW", "TRANSITIONAL_LAYER_RETIRED"]
    assert len(set(etapas)) == 7
    decisores = {decisor for _, _, decisor in sp.INTEGRATION_ITINERARY}
    assert "personas docentes clínicas" in decisores and "decisión docente" in decisores
    alcanzadas = {sp.WHERE_EACH_PIECE_STANDS[pieza] for pieza in sp.WHERE_EACH_PIECE_STANDS}
    assert alcanzadas <= {"IMPLEMENTATION", "VERIFICATION"}, "ninguna pieza pasa de la verificación"
    # La revisión clínica es la única que puede decir que la fisiología es aceptable, y es de personas.
    revision = dict((nombre, (texto, decisor)) for nombre, texto, decisor in sp.INTEGRATION_ITINERARY)
    assert revision["CLINICAL_REVIEW"][1] == "personas docentes clínicas"
    assert "TRAYECTORIAS" in revision["CLINICAL_REVIEW"][0]
    assert "no** valida la fisiología" in revision["CERTIFICATION"][0]


def test_f2_el_veredicto_es_A_y_cada_premisa_suya_esta_medida():
    """**A: no hace falta abrir la Enmienda 8 para esto.** Y las tres premisas vienen de las mediciones de arriba."""
    fila = sp.verdict(an.ADAPTER, an.THE_CASE, an.POINT, tolerance_bpm=an.TOLERANCE)
    assert fila["verdict"] == sp.VERDICT_A_NO_AMENDMENT_NEEDED
    assert fila["verdict"].startswith("A_")
    razon = fila["because"]["the_observed_rate_is_not_reachable_from_a_declared_baseline"]
    assert (razon["combinations"], razon["reaching"]) == (2501, 0)
    assert razon["shortfall_bpm"] == pytest.approx(11.5)
    assert fila["because"]["what_is_missing_is_an_input_not_a_mechanism"]["live_arrival_channels"] == \
        [sp.THE_ONLY_LIVE_ARRIVAL_CHANNEL]
    assert "no elige basal" in fila["what_this_verdict_does_not_do"]
    assert "severidad de llegada" in fila["the_clinical_decision_it_leaves_open"]


def test_f3_el_veredicto_NO_aplica_la_insercion_de_la_octava_que_la_etapa_anterior_dejo_declarada():
    """La inserción candidata sigue **declarada y no aplicada**, y este veredicto recomienda no aplicarla.

    Se comprueba contra el propio módulo que la declara —estado, fichero nuevo y el campo que insertaría— y contra la
    fuente viva del núcleo, por los dos caminos.
    """
    from phase8_chronotropic import insertion as ins
    assert ins.STATUS == "DECLARED_NOT_APPLIED"
    assert ins.WOULD_OPEN == "PHASE2_AMENDMENT_8" and ins.PREDECESSOR == "PHASE2_AMENDMENT_7"
    assert ins.new_files_exist() == {name: False for name in ins.NEW_FILES}
    fuente = (ROOT / "clinical_core" / "derived.py").read_text(encoding="utf-8")
    assert "chronotropic_baseline_rule" not in fuente, "la Enmienda 8 no está aplicada en el núcleo"
    # Y el veredicto de esta etapa es A, es decir: la inserción declarada **no** se recomienda para este problema.
    assert sp.verdict(an.ADAPTER, an.THE_CASE, an.POINT, tolerance_bpm=an.TOLERANCE)["verdict"] == sp.VERDICT_A_NO_AMENDMENT_NEEDED


# -- G. la invariancia sobre el banco entero, y el defecto que descubrió ---------------------------------------
def _every_shadow_case() -> list:
    import runtime_shadow_families as shadow
    return [(family, case) for family, adapter in sorted(shadow.ADAPTERS.items()) for case in adapter.cases]


@pytest.mark.parametrize("family,case", _every_shadow_case())
def test_g1_el_modo_inerte_es_inerte_en_TODAS_las_familias_de_la_sombra(family, case):
    """La invariancia medida sobre el **banco entero**, no sobre dos pacientes, y con la enfermedad de cada familia.

    **EL DEFECTO QUE ESTO DESCUBRIÓ, y por eso esta prueba existe.** `executable_baseline_rate` no distinguía
    «la regla está apagada» de «la regla está encendida y el caso no declara basal»: las dos ramas caían en el
    respaldo y devolvían la **observada**. De modo que con `rule=None` —el modo que la capa documenta como «el núcleo
    lee lo que lee hoy, exactamente igual»— el lector sustituto **ignoraba** la intrínseca que traen las anclas, y en
    los **9** casos del banco cuya sonda es de 80 /min sin topar el curso **cambiaba**. No se vio porque la
    invariancia anterior se midió sólo sobre los dos pacientes de GI, los únicos cuya intrínseca es `None`, donde las
    dos ramas coinciden. Reparado en `architecture.executable_baseline_rate`: apagada devuelve lo que devuelve el
    lector del núcleo capturado al importar.

    Lo que se exige aquí: con la regla apagada y con **cada una** de las dos reglas declaradas, las 61 derivadas y los
    61 estados de cada caso del banco, **con los escritores de su propia familia**, son idénticos a los
    comprometidos.
    """
    import runtime_shadow_families as shadow
    from clinical_core import integration
    adapter = shadow.ADAPTERS[family]
    anchors, writers, profile = adapter.anchors(case, an.POINT), adapter.writers(case, an.POINT), \
        adapter.profile(an.POINT)
    referencia = integration.run(anchors, writers, sp.MINUTES, profile)
    esperado = ([str(row) for row in referencia.derived()], [str(state) for state in referencia.states])
    for regla in (None,) + arq.BASELINE_RULES:
        parcheador, original = patching._Patcher(), dv.intrinsic_sinus_rate
        try:
            parcheador.setattr(dv, "intrinsic_sinus_rate", arq.core_reader_substitute(profile, rule=regla))
            candidato = integration.run(anchors, writers, sp.MINUTES, profile)
        finally:
            parcheador.restore()
        assert dv.intrinsic_sinus_rate is original
        assert ([str(row) for row in candidato.derived()],
                [str(state) for state in candidato.states]) == esperado, (family, case, regla)
        assert candidato.digest() == referencia.digest(), (family, case, regla)


def test_g2_el_reparto_del_banco_y_por_que_la_familia_migrada_no_podia_revelar_el_defecto():
    """Quiénes son los 15, y por qué los dos de GI no bastaban: su intrínseca es `None`.

    **2** casos sin intrínseca (los dos de GI, donde las dos ramas coinciden), **9** con una sonda de 80 /min **sin
    topar** —los que el respaldo movía— y **4** con la sonda **topada** en la observada, donde el respaldo devolvía
    por casualidad el mismo número. Medir sobre dos pacientes de una sola familia no podía descubrirlo.
    """
    import runtime_shadow_families as shadow
    sin_intrinseca, sin_topar, topados = [], [], []
    for family, case in _every_shadow_case():
        anchors = shadow.ADAPTERS[family].anchors(case, an.POINT)
        if anchors.intrinsic_sinus_rate is None:
            sin_intrinseca.append(case)
        elif float(anchors.intrinsic_sinus_rate) < float(anchors.hr):
            sin_topar.append(case)
        else:
            topados.append(case)
    assert sorted(sin_intrinseca) == sorted(an.CASES), "sólo los dos de GI no traen intrínseca"
    assert len(sin_topar) == 9, sin_topar
    assert len(topados) == 4, topados
    assert len(sin_intrinseca) + len(sin_topar) + len(topados) == 15
    # Y los nueve traen todos el mismo número, que es el punto medio de la banda de reposo: una sonda, no un basal.
    valores = {float(shadow.ADAPTERS[family].anchors(case, an.POINT).intrinsic_sinus_rate)
               for family, case in _every_shadow_case() if case in sin_topar}
    assert valores == {80.0}, valores
