"""La matriz única de promoción: completa, derivada, y una recomendación que no es una decisión.

Punto 1 del mandato del 2026-12-28. SÓLO LECTURA: no promueve, no elige magnitudes, no toca `clinical_core/`.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import test_phase6_promotion_matrix_analysis as pm
import test_phase6_transition_analysis as tr

AQUI = Path(__file__).resolve().parent
#: Las nueve cosas que el mandato pide por enmienda.
NUEVE = ("mechanism", "families", "pending_parameters", "grounding", "sensitivity",
         "trajectories", "depends_on", "recommendation", "acceptance")


# -- A · la matriz está completa y es única ------------------------------------------------------------------------

def test_a1_hay_una_fila_por_enmienda_y_ninguna_de_mas():
    # ADAPTADO el 2026-12-31 (TD-870): 8 -> 10 filas. Las DOS que entran son los destinos que `DESTINATIONS` ya
    # declaraba para los dos mecanismos del mandato del 2026-12-29 —`intravascular_balance` (punto 3) y
    # `consciousness_recovery` (punto 2)—, que llegaron con su fila allí y sin la suya aquí. Lo que este archivo
    # protege NO cambia: la igualdad de conjuntos de las dos líneas que rodean al conteo es la guarda real, y es la
    # que siempre valió; el conteo sólo dice cuántas hay. Una fila que aparezca o desaparezca sigue poniendo esto
    # rojo, y desde hoy `pm.matrix_problems()` dice CUÁL y en qué dirección, en vez de un `KeyError` sin nombre.
    filas = pm.amendments()
    assert sorted(filas) == sorted(tr.amendments()), "la matriz cubre exactamente las enmiendas del árbol"
    assert len(filas) == 10
    assert sorted(pm.MATRIX) == sorted(tr.amendments()), "ninguna fila huérfana"
    assert pm.matrix_problems() == [], pm.matrix_problems()


def test_a2_cada_fila_trae_las_nueve_cosas_que_el_mandato_pide():
    for nombre, fila in pm.amendments().items():
        for clave in NUEVE:
            assert clave in fila, (nombre, clave)
            assert fila[clave] not in (None, ""), (nombre, clave)


def test_a3_una_enmienda_que_agrupa_dos_modulos_tiene_UNA_fila():
    """`AMENDMENT_6_CONDUCTION` lleva la conducción y su sustrato: una enmienda, no dos filas."""
    fila = pm.amendments()["AMENDMENT_6_CONDUCTION"]
    assert fila["modules"] == ("bradycardia", "membrane_excitability")
    assert len(fila["mechanism"]) == 2, "los dos mecanismos, en una sola fila"
    assert len(fila["retired_when"]) == 2, "y los dos criterios de retiro"


def test_a4_el_mecanismo_y_el_retiro_se_LEEN_de_la_tabla_ya_publicada():
    """Una segunda copia se desincronizaría. Se comprueba que es la misma, no una paralela."""
    fuente = (AQUI / "test_phase6_promotion_matrix_analysis.py").read_text(encoding="utf-8")
    assert "tr.DESTINATIONS" in fuente
    for nombre, fila in pm.amendments().items():
        for modulo in fila["modules"]:
            assert tr.DESTINATIONS[modulo]["what"] in fila["mechanism"], (nombre, modulo)
            assert tr.DESTINATIONS[modulo]["retired_when"] in fila["retired_when"], (nombre, modulo)


# -- B · las familias beneficiadas se miden sobre el banco ----------------------------------------------------------

def test_b1_toda_familia_nombrada_existe_en_el_banco():
    import clinical_cases as clc
    for nombre, fila in pm.amendments().items():
        for familia in fila["families"]:
            assert familia in clc.FAMILIES, (nombre, familia)
            assert clc.FAMILIES[familia]["variants"], (nombre, familia)


def test_b2_la_utilidad_transversal_es_una_medida_y_no_una_opinion():
    """El número de familias de la prioridad sale de la lista, no de un juicio escrito aparte."""
    for fila in pm.priority():
        assert fila["families_reached"] == len(pm.amendments()[fila["amendment"]]["families"])


def test_b3_la_consciencia_es_la_mas_transversal_y_el_hemotorax_la_menos():
    por_familias = {f["amendment"]: f["families_reached"] for f in pm.priority()}
    assert por_familias["AMENDMENT_6_CONSCIOUSNESS"] == 6
    assert por_familias["AMENDMENT_6_THORACIC"] == 1


# -- C · fundamento: lo establecido, lo inferido y lo elegido, separados --------------------------------------------

def test_c1_cada_fila_separa_los_tres_grados():
    for nombre, fila in pm.amendments().items():
        grados = set(fila["grounding"])
        assert grados <= {pm.ESTABLISHED, pm.REASONED, pm.MODELLING}, (nombre, grados)
        assert fila["grounding"].get(pm.ESTABLISHED), f"{nombre}: ninguna enmienda sin fundamento establecido"


def test_c2_los_parametros_pendientes_son_exactamente_las_decisiones_de_modelado():
    """No hay un segundo sitio donde se diga qué falta: es la misma lista, por construcción."""
    for nombre, fila in pm.amendments().items():
        assert tuple(fila["grounding"].get(pm.MODELLING, ())) == fila["pending_parameters"], nombre


def test_c3_las_dos_sin_parametros_pendientes_son_las_dos_que_se_recomienda_promover_primero():
    sin_parametros = sorted(n for n, f in pm.amendments().items() if not f["pending_parameters"])
    assert sin_parametros == ["AMENDMENT_6_CONSCIOUSNESS", "AMENDMENT_6_HAEMORRHAGE"]
    primeras = [f["amendment"] for f in pm.priority()[:2]]
    assert sorted(primeras) == sin_parametros


def test_c4_ninguna_magnitud_se_declara_establecida():
    """El error que esta separación impide: presentar una elección como un hecho."""
    for nombre, fila in pm.amendments().items():
        establecido = " ".join(fila["grounding"].get(pm.ESTABLISHED, ()))
        for parametro in fila["pending_parameters"]:
            assert parametro not in establecido, (nombre, parametro)


# -- D · trayectorias de pacientes completos: se dice cuáles hay y cuáles no ----------------------------------------

def test_d1_cada_fila_dice_si_hay_paciente_completo_y_no_se_lo_inventa():
    """El mandato pide evaluar «mediante pacientes completos». Donde no hay, se dice que no hay."""
    for nombre, fila in pm.amendments().items():
        texto = fila["trajectories"]
        assert texto.startswith(("SÍ", "NO", "PARCIAL")), (nombre, texto[:40])
        if texto.startswith("NO"):
            assert "haría falta" in texto or "no tiene adaptador" in texto or "no hay" in texto, nombre


def test_d2_cinco_de_diez_tienen_paciente_completo_hoy():
    # ADAPTADO el 2026-12-31 (TD-870): de 4 de 8 a 5 de 10. La que entra a la lista es UNA,
    # `AMENDMENT_8_INTRAVASCULAR_BALANCE`, y entra porque sus diez trayectorias de
    # `GI_INTRAVASCULAR_BALANCE_TRAJECTORIES_V1` son dos pacientes enteros × cinco brazos, ya publicadas y con su
    # huella; `AMENDMENT_9_CONSCIOUSNESS_RECOVERY` NO entra y su fila dice por qué. Las cuatro anteriores están las
    # cuatro, con el mismo nombre: ninguna salió. Lo que esto protege sigue siendo que la lista se derive del texto
    # declarado y no de un juicio aparte, y que una fila no pueda decir «sí» sin decir cuál es el paciente.
    con = sorted(n for n in pm.amendments() if pm.has_a_complete_patient(n))
    assert con == ["AMENDMENT_6_CONDUCTION", "AMENDMENT_6_CONSCIOUSNESS",
                   "AMENDMENT_6_HAEMORRHAGE", "AMENDMENT_6_SOURCE_CONTROL",
                   "AMENDMENT_8_INTRAVASCULAR_BALANCE"], con


def test_d3_la_trayectoria_de_la_conduccion_es_reproducible_y_dice_lo_que_dice():
    """La única cuyo paciente completo se puede recorrer aquí mismo: se recorre, no se cita."""
    import phase5_families.bradycardia as fam
    curso = [fam.conduction_reading("bradycardia_hyperk_63m", calcium_given_at=5, minute=m)
             for m in (4, 7, 20, 40)]
    assert all(c["potassium_mmol_l"] == 7.6 for c in curso), "el potasio no se mueve"
    assert len({c["membrane"]["resting_mv"] for c in curso}) == 1, "el reposo tampoco"
    assert len({c["membrane"]["threshold_mv"] for c in curso}) == 2, "sólo el umbral"
    assert curso[1]["conduction_impairment"] < curso[0]["conduction_impairment"]
    assert curso[3]["conduction_impairment"] == curso[0]["conduction_impairment"]
    texto = pm.amendments()["AMENDMENT_6_CONDUCTION"]["trajectories"]
    assert "7,6" in texto and "minuto 40" in texto


def test_d4_un_mecanismo_sin_escritor_no_puede_tener_paciente_completo():
    """Coherencia medida. *[2026-12-31, `TD-1100`]* `trauma` **ya** tiene adaptador, así que la razón de esta fila
    ya no puede ser «no tiene adaptador»: lo que falta es el escritor del mecanismo torácico. Se mide sobre el
    paciente del hemotórax, que es el único que lo tendría: su saturación no se mueve con el drenaje."""
    import runtime_shadow_families as rsf
    import phase5_families.trauma_haemorrhage as tr
    assert "trauma" in rsf.REGISTERED_ADAPTERS
    assert [f for f in ("trauma", "renal_colic") if f not in rsf.REGISTERED_ADAPTERS] == ["renal_colic"]
    fila = pm.amendments()["AMENDMENT_6_THORACIC"]
    assert fila["families"] == ("trauma",)
    assert fila["trajectories"].startswith("NO")
    assert "no tienen escritor" in fila["trajectories"]
    # la medición que lo sostiene: con la fuente torácica cerrada del todo, la saturación es la misma con y sin drenaje
    writer = rsf.REGISTERED_ADAPTERS["trauma"].writers("trauma_hemothorax_41m", rsf.COMMITTED)[0]
    assert set(writer.rates_ml_per_min) == {"thoracic"}
    probe = writer.contribute(_arrival_state(), 1, (), None, None)
    assert probe.deltas == () and [flow.process.value for flow in probe.blood] == ["whole_blood_loss"]


def _arrival_state():
    """El estado de llegada del paciente del hemotórax, para pinchar al escritor sin correr una trayectoria."""
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv
    adapter = rsf.REGISTERED_ADAPTERS["trauma"]
    anchors = adapter.anchors("trauma_hemothorax_41m", rsf.COMMITTED)
    return dv.arrival_state(anchors, adapter.profile(rsf.COMMITTED))


# -- E · dependencias y orden --------------------------------------------------------------------------------------

def test_e1_toda_dependencia_nombra_una_enmienda_que_existe():
    nombres = set(pm.amendments())
    for nombre, fila in pm.amendments().items():
        for dep in fila["depends_on"]:
            assert dep in nombres, (nombre, dep)
            assert dep != nombre, f"{nombre} no depende de sí misma"


def test_e2_el_grafo_de_dependencias_no_tiene_ciclos():
    filas = pm.amendments()
    def alcanza(desde, objetivo, vistos=None):
        vistos = vistos or set()
        for dep in filas[desde]["depends_on"]:
            if dep == objetivo or (dep not in vistos and alcanza(dep, objetivo, vistos | {dep})):
                return True
        return False
    for nombre in filas:
        assert not alcanza(nombre, nombre), f"ciclo en {nombre}"


def test_e3_ninguna_enmienda_va_antes_que_aquella_de_la_que_depende():
    puesto = {f["amendment"]: f["rank"] for f in pm.priority()}
    for nombre, fila in pm.amendments().items():
        for dep in fila["depends_on"]:
            assert puesto[dep] < puesto[nombre], (nombre, dep, puesto[nombre], puesto[dep])


def test_e4_los_tres_criterios_del_mandato_estan_y_se_miden():
    assert len(pm.PRIORITY_CRITERIA) == 3
    texto = " ".join(pm.PRIORITY_CRITERIA)
    assert "transversal" in texto and "madurez" in texto and "dependencia" in texto
    for fila in pm.priority():
        for clave in ("families_reached", "pending_parameters", "has_a_complete_patient", "depends_on"):
            assert clave in fila, clave


def test_e5_las_recomendadas_son_las_de_cero_dependencias_con_paciente_completo():
    """El orden no es una opinión: sale de los tres criterios medidos."""
    recomendadas = pm.recommended_now()
    assert recomendadas == ("AMENDMENT_6_CONSCIOUSNESS", "AMENDMENT_6_HAEMORRHAGE",
                            "AMENDMENT_6_CONDUCTION"), recomendadas
    for nombre in recomendadas:
        assert pm.amendments()[nombre]["depends_on"] == (), nombre
        assert pm.has_a_complete_patient(nombre), nombre


# -- F · recomendar no es decidir ------------------------------------------------------------------------------

def test_f1_ninguna_fila_esta_decidida_ni_validada():
    for nombre, fila in pm.amendments().items():
        assert fila["decided"] is False, nombre
        assert fila["clinically_validated"] is False, nombre
    assert "una decisión: todas las filas llevan `decided: False`" in pm.summary()["this_is_not"]


def test_f2_las_cinco_que_no_se_recomienda_promover_dicen_que_hacer_mientras_tanto():
    """No basta decir «no»: el mandato pide no detener el desarrollo esperando una aprobación."""
    for fila in pm.priority():
        if fila["recommended"]:
            continue
        texto = pm.amendments()[fila["amendment"]]["recommendation"]
        assert texto.startswith("NO promover"), fila["amendment"]
        assert ("recomiendo" in texto or "Primero" in texto or "sí" in texto.lower()), fila["amendment"]


def test_f3_las_recomendaciones_citan_lo_medido_y_no_una_intuicion():
    import re
    for nombre, fila in pm.amendments().items():
        texto = fila["recommendation"] + " " + fila["sensitivity"]
        assert re.search(r"\d", texto), f"{nombre}: una recomendación sin una sola cifra medida"


def test_f4_las_decisiones_docentes_ya_tomadas_no_se_reabren():
    """El residual torácico y la basal del lactato: el mandato dijo que no, y la matriz lo refleja."""
    toracico = pm.amendments()["AMENDMENT_6_THORACIC"]
    assert "NINGUNA de las tres se adopta" in toracico["sensitivity"]
    assert "no se adopte ninguna de las tres" in toracico["recommendation"]
    lactato = pm.amendments()["AMENDMENT_6_LACTATE"]
    assert "NO es la referencia fisiológica" in lactato["sensitivity"]
    assert "prohíbe expresamente" in lactato["recommendation"]


def test_f5_cada_fila_trae_criterio_de_aceptacion_y_de_retiro():
    for nombre, fila in pm.amendments().items():
        assert len(fila["acceptance"]) > 40, nombre
        assert fila["retired_when"], nombre
        assert all(len(r) > 20 for r in fila["retired_when"]), nombre


def test_f6_no_se_promueven_todas_a_la_vez():
    """El mandato lo dice: «No es necesario promover las ocho simultáneamente»."""
    # ADAPTADO el 2026-12-31 (TD-870): el total pasa de 8 a 10 por las dos filas que faltaban. Lo que esta prueba
    # protege es la DESIGUALDAD, no el total: se recomiendan 3 y hay más de 3, así que la recomendación sigue sin
    # ser «todas». Las recomendadas siguen siendo exactamente 3 y son las mismas tres, lo que `test_e5` fija por
    # nombre: ninguna de las dos filas nuevas se recomienda promover.
    assert len(pm.recommended_now()) == 3
    assert len(pm.amendments()) == 10
    assert len(pm.recommended_now()) < len(pm.amendments())


# -- G · esta capa no toca nada ----------------------------------------------------------------------------------

def test_g1_no_se_toco_el_nucleo_ni_el_lector():
    import subprocess
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True,
                            cwd=str(AQUI)).stdout
    tocados = [l for l in salida.split() if l]
    # Ver `test_phase6_transition_analysis.undeclared_edits`: del núcleo sólo lo que la etapa activa declara.
    assert tr.undeclared_edits(tocados, forbidden=("family_parser.py", "active_order_context.py",
                                                  "family_engine.py", "clinical_cases.py")) == [], tocados


def test_g2_la_guarda_de_transitoriedad_sigue_verde():
    """Preparar la promoción no puede romper lo que mantiene la capa transitoria."""
    assert tr.transition_problems() == [], tr.transition_problems()


# -- H · el documento se genera, no se escribe --------------------------------------------------------------------

def test_h1_el_documento_publicado_es_exactamente_el_generado():
    """Como los otros dos documentos generados del repositorio: editarlo a mano pone esta prueba roja."""
    publicado = (AQUI / pm.DOCUMENT).read_text(encoding="utf-8")
    assert publicado == pm.render(), ("regenerar con: python3.11 -c \"import pathlib, "
                                      "test_phase6_promotion_matrix_analysis as pm; "
                                      "pathlib.Path(pm.DOCUMENT).write_text(pm.render(), encoding='utf-8')\"")


def test_h2_el_documento_dice_que_no_se_edita_a_mano():
    publicado = (AQUI / pm.DOCUMENT).read_text(encoding="utf-8")
    assert "No editar a mano" in publicado
    assert "ninguna decisión tomada" in publicado


def test_h3_el_documento_trae_el_paciente_completo_recorrido_y_no_citado():
    """El mandato pide pacientes completos, no números aislados: la tabla sale de recorrer al paciente."""
    publicado = (AQUI / pm.DOCUMENT).read_text(encoding="utf-8")
    for minuto, k, reposo, umbral, dist, det, estado in pm._patient_course():
        assert "| %d | %.1f | %.1f | %.1f | %.1f | %.3f | `%s` |" % (
            minuto, k, reposo, umbral, dist, det, estado) in publicado, minuto
    assert "El potasio **no se mueve en ninguna fila**" in publicado


def test_h4_el_documento_trae_las_nueve_cosas_de_cada_enmienda():
    publicado = (AQUI / pm.DOCUMENT).read_text(encoding="utf-8")
    for etiqueta in ("**Mecanismo que incorpora**", "**Fundamento fisiológico y evidencia**",
                     "**Parámetros pendientes:**", "**Rango de sensibilidad estudiado.**",
                     "**Trayectorias representativas.**", "**Dependencias:**", "**Recomendación razonada.**",
                     "**Criterio de aceptación.**", "**Criterio de retiro de la capa "):
        # ADAPTADO el 2026-12-31 (TD-870): 8 -> 10, una por fila. El conteo se deriva del propio conjunto para que
        # una fila nueva no deje nueve etiquetas y un número viejo; lo que protege —que las nueve cosas del mandato
        # estén en TODAS las filas del documento, sin faltar en ninguna— es lo mismo y se comprueba igual.
        assert publicado.count(etiqueta) == len(pm.amendments()), (etiqueta, publicado.count(etiqueta))


def test_h5_el_documento_no_presenta_una_decision_de_modelado_como_evidencia():
    publicado = (AQUI / pm.DOCUMENT).read_text(encoding="utf-8")
    # ADAPTADO el 2026-12-31 (TD-870): 8 -> 10, por la misma razón y derivado igual.
    assert publicado.count("Decisión de modelado — **no** evidencia") == len(pm.amendments())
    assert "Recomendar no es elegir" in publicado
    assert "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`" in publicado
