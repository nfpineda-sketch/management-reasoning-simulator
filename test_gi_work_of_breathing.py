"""P14-03: la RESPUESTA FISIOLÓGICA del par del mandato, medida — y el soporte aplicado, cerrado con su cifra.

QUÉ PIDE EL MANDATO. «Desarrolla también los dos campos todavía ausentes: `respiratory_support` y
`work_of_breathing`, **distinguiendo el soporte aplicado de la respuesta fisiológica**», con 17/17 «cuando sus
mecanismos lo permitan, **sin forzar artificialmente estas cifras**».

QUÉ MIDE ESTE ARNÉS. Es **sólo lectura**: no elige ninguna magnitud, no declara ningún parámetro, no toca
`clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, las concesiones ni ningún registro sellado, y
no concede ninguna autoridad.

  * **`respiratory_support` · NO alcanzable, y con cifra.** De las **cuatro** ramas que la sala muestra en esa fila,
    **una** llega al núcleo —el dispositivo de oxígeno, como una **fracción inspirada**— y **tres** no llegan a
    nada. Y no es sólo que se pierda la palabra: con una orden de VNI en una sesión real el propio motor heredado
    lleva su FiO₂ a 0,60, el núcleo se queda en 0,21 y la tabla de comparación **certificada** registra una
    divergencia de `fio2`, que declara `exact`. La celda enseñaría aire ambiente para un paciente con mascarilla
    puesta, y por eso ahora **lo dice**.
  * **`work_of_breathing` · SÍ alcanzable, por la cantidad que el núcleo ya calcula.** Los cuatro mecanismos que
    P14-01 midió ausentes siguen ausentes, y los cuatro se midieron sobre el **canal de distrés** del núcleo. Lo que
    faltaba medir es que la carga respiratoria de **esta** familia no es ese canal: el motor heredado la deriva de
    la **circulación**, y la circulación **es** una cantidad del núcleo —la tabla certificada la declara `exact`
    contra `state.V`—. El número es del núcleo; la regla que lo convierte en palabra es la del motor heredado,
    **llamada y no reimplementada**; la palabra de autoría es del caso. **Nada se elige aquí.**

LO QUE SIGUE ABIERTO Y NO SE RESPONDE. Si la carga respiratoria de esta familia **debe** leerse como su carga
circulatoria (`TD-1800`), y el escritor y el lector del canal de distrés del núcleo (`S-3` / `TD-453`).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

import runtime_shadow_families as fam
import work_of_breathing as wob
from candidate_lab import bedside, session as lab

ROOT = Path(__file__).resolve().parent
CASOS = ("gi_bleed_57m", "gi_bleed_72f")
BASE = {"MRS_CANDIDATE_LAB": "on", "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_OFFLINE_CASES": "1"}
ESFUERZO = {"MRS_CANDIDATE_LAB_WORK_OF_BREATHING": "on"}
SOPORTE = {"MRS_CANDIDATE_LAB_RESPIRATORY_SUPPORT": "on"}
#: Los cuatro campos que la fila del soporte de la sala lee, copiados de `family_engine` y fijados por AST.
CAMPOS_DE_LA_FILA = ("invasive", "niv", "bag_mask", "oxygen_device")


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    """Una sesión REAL. Las variables van al entorno del PROCESO: la sombra las lee de ahí."""
    def abrir(case_id=CASOS[0], **extra):
        entorno = {**BASE, "MRS_CANDIDATE_LAB_STORE": str(tmp_path), **extra}
        for clave, valor in entorno.items():
            monkeypatch.setenv(clave, valor)
        for clave in ((set(ESFUERZO) | set(SOPORTE)) - set(extra)):
            monkeypatch.delenv(clave, raising=False)
        return lab.LabSession(case_id, entorno)
    return abrir


def _celdas(ses, minute=None):
    return {item["key"]: item for item in ses.panel(minute)["cells"]}


# == a · `respiratory_support`: qué cantidad lleva el núcleo ahí, y por qué no es la de la fila ===================

def test_a1_la_fila_de_la_sala_lee_cuatro_campos_y_ninguno_es_una_variable_del_paciente():
    """La fila es **logística**: un hecho del encuentro. Se fija contra su fuente, entera."""
    texto = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    linea = ('o["respiratory_support"] = "Invasive ventilation" if f["invasive"] else "NIV" if f["niv"] '
             'else "Bag-mask ventilation" if f["bag_mask"] else f["oxygen_device"]')
    assert linea in texto
    for campo in CAMPOS_DE_LA_FILA:
        assert f'f["{campo}"]' in linea or f'f["{campo}"]' in texto, campo


def test_a2_las_clases_de_orden_que_escriben_esa_fila_se_barren_del_arbol_y_son_cuatro():
    """La lista del laboratorio no se escribe a mano: se deriva de `family_engine` y aquí se repite el barrido."""
    arbol = ast.parse((ROOT / "family_engine.py").read_text(encoding="utf-8"))
    encontradas: set = set()

    class Visitante(ast.NodeVisitor):
        def __init__(self):
            self.pila: list = []

        def visit_If(self, nodo):
            self.pila.append(ast.unparse(nodo.test))
            for hijo in nodo.body:
                self.visit(hijo)
            self.pila.pop()
            for hijo in nodo.orelse:
                self.visit(hijo)

        def generic_visit(self, nodo):
            if isinstance(nodo, (ast.Assign, ast.AugAssign, ast.Expr)):
                texto = ast.unparse(nodo)
                # El motor escribe esos campos de DOS maneras, y las dos cuentan: por clave
                # (`f['niv'] = ...`) y por `f.update(oxygen_device=...)`. Mirar sólo la primera dejaba
                # fuera precisamente la rama del oxígeno, que es la única que sí llega al núcleo.
                escribe = any(f"f['{campo}']" in texto for campo in CAMPOS_DE_LA_FILA) or (
                    "f.update(" in texto and any(f"{campo}=" in texto for campo in CAMPOS_DE_LA_FILA))
                if escribe:
                    for prueba in self.pila:
                        for grupo in re.findall(r"kind (?:==|in) (\{[^}]*\}|'[a-z_]+')", prueba):
                            encontradas.update(re.findall(r"'([a-z_]+)'", grupo))
            super().generic_visit(nodo)

    Visitante().visit(arbol)
    assert sorted(encontradas) == sorted(lab.RESPIRATORY_SUPPORT_KINDS), sorted(encontradas)
    assert len(lab.RESPIRATORY_SUPPORT_KINDS) == 4


def test_a3_de_las_cuatro_ramas_solo_la_del_oxigeno_tiene_destino_en_el_nucleo():
    """Y lo declaran los propios adaptadores registrados: ninguno mapea una ventilación."""
    assert "oxygen" in tuple(fam.ADAPTERS["gi_bleed"].maps)
    for nombre, adaptador in fam.ADAPTERS.items():
        for rama in ("invasive", "niv", "bag_mask", "intubation"):
            assert rama not in tuple(adaptador.maps), (nombre, rama)


def test_a4_con_una_orden_de_vni_el_nucleo_se_queda_en_aire_ambiente_y_el_motor_no(sesion):
    """La medición que cierra la fila: no se pierde sólo la palabra, se pierde la **fracción**."""
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Start NIV, BiPAP, IPAP 12, EPAP 5, FiO2 60%.")
    ses.order("Reassess in 10 minutes.")
    estado = ses.enc.state
    assert (estado.get("observable") or {}).get("respiratory_support") == "NIV"
    assert float((estado.get("family_state") or {}).get("oxygen_fio2")) == pytest.approx(0.60)
    ajustes = ses.applied_support()
    assert ajustes and float(ajustes[max(ajustes)]["fio2"]) == pytest.approx(0.21)
    # La orden es un hueco de mapeo declarado, y la tabla CERTIFICADA registra la divergencia de `fio2`.
    assert [hueco for hueco in ses.unrepresented_orders() if hueco.get("kind") == "niv"]
    divergencias = [registro for minuto in (getattr(ses.enc.shadow, "minutes", []) or [])
                    for registro in (minuto.divergences or ()) if getattr(registro, "variable", None) == "fio2"]
    assert divergencias, "la divergencia de `fio2` es la medición, y es la que cierra la fila"
    from clinical_core import comparison
    fio2 = next(item for item in comparison.VARIABLES if item.name == "fio2")
    assert fio2.kind == "exact", "el núcleo declara esta cantidad `exact`: la divergencia no es ruido de redondeo"


def test_a5_la_celda_del_soporte_dice_que_no_lleva_todo_el_soporte_puesto(sesion):
    """Sin esto la celda enseñaría 0,21 para un paciente al 60 %. La compuerta lo exige, con control positivo."""
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Start NIV, BiPAP, IPAP 12, EPAP 5, FiO2 60%.")
    celda = _celdas(ses)["respiratory_support"]
    assert celda["support_not_received_by_the_core"] == ("niv",)
    assert "did NOT receive" in str(celda["support_incomplete_because"])
    assert celda["value"] == pytest.approx(0.21)
    assert bedside.presentation_problems(ses.panel()["cells"]) == []
    # CONTROL POSITIVO: si la celda nombra el hueco y no dice qué significa, la presentación se rechaza.
    celdas = [dict(item) for item in ses.panel()["cells"]]
    for item in celdas:
        if item["key"] == "respiratory_support":
            item["support_incomplete_because"] = None
    assert any("without saying what that means for its number" in problema
               for problema in bedside.presentation_problems(celdas))


def test_a6_sin_orden_de_soporte_no_representada_la_celda_no_dice_nada_de_mas(sesion):
    """El control negativo de la regla: una orden de oxígeno SÍ llega, y entonces no hay nada que declarar."""
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Give 4 L of oxygen by nasal cannula.")
    celda = _celdas(ses)["respiratory_support"]
    assert celda["support_not_received_by_the_core"] == ()
    assert celda["support_incomplete_because"] is None
    assert celda["value"] == pytest.approx(0.37)
    assert celda["provenance"] == bedside.ANOTHER_QUANTITY, "sigue siendo otra cantidad: la fila nombra un dispositivo"


# == b · `work_of_breathing`: la carga de esta familia no es el canal de distrés ==================================

def test_b1_la_carga_de_esta_familia_es_la_circulacion_y_se_lee_del_arbol():
    """La línea del motor, fijada contra su fuente: si la familia cambia de determinante, esto se pone rojo."""
    arbol = ast.parse((ROOT / "family_engine.py").read_text(encoding="utf-8"))
    ramas = [nodo for nodo in ast.walk(arbol)
             if isinstance(nodo, ast.If) and ast.unparse(nodo.test) == "family == 'gi_bleed'"]
    cuerpos = [ast.unparse(sentencia) for rama in ramas for sentencia in rama.body]
    assert "effort = 1 + (circulation - 1)" in cuerpos, cuerpos
    # Y la carga que la regla recibe es exactamente ese esfuerzo.
    texto = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    assert 'f["respiratory_load"] = float(effort)' in texto
    assert "wob = work_of_breathing.describe(family, baseline_wob, effort, f, support)" in texto


def test_b2_la_circulacion_del_motor_es_una_cantidad_del_nucleo_por_la_tabla_certificada():
    """La correspondencia no se declara aquí: la declara el núcleo, `exact`, y con su propio factor."""
    from clinical_core import comparison
    from clinical_core.derived import LEGACY_ML_PER_CIRCULATION_UNIT
    fila = next(item for item in comparison.VARIABLES if item.name == "V_ml_eq")
    assert fila.kind == "exact" and fila.unit == "mL-eq"
    assert "circulation" in str(fila.note)
    # La conversión del laboratorio es la INVERSA exacta de la que esa fila usa, con el factor del núcleo.
    for circulacion in (0.5, 1.0, 1.37):
        volumen = (1.0 - circulacion) * LEGACY_ML_PER_CIRCULATION_UNIT
        assert fam.legacy_load_from_core_volume(volumen) == pytest.approx(circulacion)
    assert fam.legacy_load_from_core_volume(None) is None
    assert fam.legacy_load_from_core_volume(True) is None


def test_b3_la_regla_no_se_reimplementa_se_llama():
    """Lo que impide que esta capa elija una magnitud: el coeficiente y la escalera son del módulo de la decisión."""
    fuente = (ROOT / "runtime_shadow_families.py").read_text(encoding="utf-8")
    assert "wob.describe(" in fuente
    for numero in ("3.0", "1.25", "25"):
        assert f"= {numero}" not in fuente.split("P14-03")[-1], numero
    lectura = fam.work_of_breathing_reading({"V": -333.33}, family="gi_bleed", authored_word="Normal")
    assert lectura["levels_per_unit"] == wob.LEVELS_PER_UNIT["gi_bleed"]
    assert lectura["exhaustion_load"] == wob.EXHAUSTION_LOAD
    assert lectura["exhaustion_min"] == wob.EXHAUSTION_MIN
    assert lectura["work_of_breathing"] == wob.describe("gi_bleed", "Normal", lectura["respiratory_load"])


def test_b4_la_palabra_de_autoria_se_lee_del_caso_y_nunca_se_supone():
    """Sin palabra declarada, se rehúsa. Suponer «Normal» sería inventar el punto de partida de la escalera."""
    for caso in CASOS:
        assert fam.authored_work_of_breathing("gi_bleed", caso) == "Normal"
    assert fam.authored_work_of_breathing("gi_bleed", "no_existe") is None
    assert fam.authored_work_of_breathing("no_existe", CASOS[0]) is None
    assert fam.work_of_breathing_reading({"V": -333.33}, family="gi_bleed", authored_word="") is None
    assert fam.work_of_breathing_reading({}, family="gi_bleed", authored_word="Normal") is None


@pytest.mark.parametrize("case_id", CASOS)
def test_b5_la_palabra_viaja_en_una_sesion_real_y_la_celda_la_muestra(sesion, case_id):
    """Lo que el mandato prohíbe dar por integrado sin medirlo: la celda, en la sesión."""
    ses = sesion(case_id, **ESFUERZO)
    for texto in ("Reassess in 20 minutes.", "Transfuse 2 units of packed red cells.", "Reassess in 20 minutes."):
        ses.order(texto)
    assert ses.work_of_breathing_declared() is True
    palabras = ses.work_of_breathing_words()
    assert len(palabras) > 30, "la medición necesita una corrida de verdad"
    celda = _celdas(ses)["work_of_breathing"]
    assert celda["provenance"] == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE
    assert celda["core_key"] == "label:work_of_breathing"
    assert celda["from_a_pinned_label_rule"] is True
    assert celda["value"] in wob.LEVELS or celda["value"] == wob.EXHAUSTED
    assert celda["unavailable_because"] is None
    assert bedside.presentation_problems(ses.panel()["cells"]) == []


def test_b6_sin_la_bandera_la_celda_vuelve_a_lo_que_era_y_sigue_diciendo_que_le_falta(sesion):
    """Apagado por omisión. Y una celda que cae a «no producido» no puede perder el mecanismo que le falta."""
    ses = sesion()
    ses.order("Reassess in 20 minutes.")
    assert ses.work_of_breathing_declared() is False and ses.work_of_breathing_words() == {}
    celda = _celdas(ses)["work_of_breathing"]
    assert celda["value"] is None and celda["provenance"] == bedside.NOT_PRODUCED
    assert "NO WRITER" in str(celda["missing_mechanism"])
    assert bedside.presentation_problems(ses.panel()["cells"]) == []
    # CONTROL POSITIVO de la regla nueva: perder ese texto al caer a «no producido» se rechaza.
    celdas = [dict(item) for item in ses.panel()["cells"]]
    for item in celdas:
        if item["key"] == "work_of_breathing":
            item["missing_mechanism"] = None
    assert any("dropped the missing mechanism its field declares" in problema
               for problema in bedside.presentation_problems(celdas))


# == c · la distinción del mandato, en los DOS sentidos ==========================================================

def test_c1_soporte_sin_cambio_de_trabajo(sesion):
    """Primer sentido: la orden de oxígeno mueve el soporte aplicado y **no** mueve la respuesta fisiológica."""
    ses = sesion(**{**ESFUERZO, **SOPORTE})
    ses.order("Reassess in 20 minutes.")
    antes = _celdas(ses)
    ses.order("Give 4 L of oxygen by nasal cannula.")
    ses.order("Reassess in 20 minutes.")
    despues = _celdas(ses)
    assert antes["respiratory_support"]["value"] == pytest.approx(0.21)
    assert despues["respiratory_support"]["value"] == pytest.approx(0.37)
    assert despues["work_of_breathing"]["value"] == antes["work_of_breathing"]["value"]
    # Y la carga tampoco: el oxígeno no entra en la coordenada de carga de esta familia.
    palabras = ses.work_of_breathing_words()
    minutos = sorted(palabras)
    cargas = {round(palabras[minuto]["respiratory_load"], 9) for minuto in minutos if minuto <= 20}
    assert len(cargas) > 1, "la carga se mueve por el sangrado, que es otra cosa"


def test_c2_cambio_de_trabajo_sin_cambio_de_soporte(sesion):
    """Segundo sentido: sin ninguna orden de soporte, la palabra cambia. Dos pacientes, el mismo aire ambiente."""
    ses = sesion(**{**ESFUERZO, **SOPORTE})
    for _ in range(4):
        ses.order("Reassess in 30 minutes.")
    palabras = ses.work_of_breathing_words()
    serie = [palabras[minuto]["work_of_breathing"] for minuto in sorted(palabras)]
    assert len(set(serie)) > 1, "la respuesta fisiológica se mueve sin que nadie toque el soporte"
    assert serie[0] == "Normal" and "Mildly increased" in serie
    ajustes = ses.applied_support()
    assert {round(float(fila["fio2"]), 9) for fila in ajustes.values()} == {0.21}, "el soporte no se movió"
    assert _celdas(ses)["respiratory_support"]["support_not_received_by_the_core"] == ()


def test_c3_un_ajuste_de_soporte_no_es_la_palabra_del_esfuerzo_y_la_compuerta_lo_separa(sesion):
    """Las dos celdas son de clases distintas y ninguna se cuenta como la otra."""
    ses = sesion(**{**ESFUERZO, **SOPORTE})
    ses.order("Reassess in 20 minutes.")
    panel = ses.panel()
    assert panel["applied_support_carried_by_the_core"] == ["respiratory_support"]
    assert "work_of_breathing" in panel["by_a_pinned_label_rule"]
    assert "respiratory_support" not in panel["by_a_pinned_label_rule"]
    assert "work_of_breathing" not in panel["applied_support_carried_by_the_core"]
    assert "work_of_breathing" not in panel["sustained_by_the_core"]


# == d · donde las dos mitades se tocan: el reloj de agotamiento, que falla cerrado ===============================

def test_d1_el_reloj_solo_se_pone_a_cero_con_soporte_y_nunca_sube():
    """La razón por la que una ventana incompleta es demostrablemente independiente del soporte."""
    fuente = (ROOT / "work_of_breathing.py").read_text(encoding="utf-8")
    assert 'if supported or load < EXHAUSTION_LOAD:\n        f["high_load_min"] = 0' in fuente
    assert "return not supported and int(f.get(\"high_load_min\", 0)) >= EXHAUSTION_MIN" in fuente
    # Y el soporte del motor son los tres campos que el núcleo no recibe.
    assert fam.WOB_VENTILATORY_SUPPORT_FIELDS == ("invasive", "niv", "bag_mask")
    assert 'support = f["invasive"] or f["niv"] or f["bag_mask"]' in (
        ROOT / "family_engine.py").read_text(encoding="utf-8")


def test_d2_la_ventana_del_reloj_muerde_y_no_muerde_donde_debe():
    """Control positivo y negativo de la guarda, sobre series construidas: una ventana justa y una con un hueco."""
    alto = [1.30] * 40
    assert fam._clock_window_is_full(alto, wob.EXHAUSTION_MIN - 1) is True
    assert fam._clock_window_is_full(alto, wob.EXHAUSTION_MIN - 2) is False, "24 minutos no son 25"
    con_hueco = list(alto)
    con_hueco[5] = 1.24
    assert fam._clock_window_is_full(con_hueco, wob.EXHAUSTION_MIN - 1) is False
    assert fam._clock_window_is_full(con_hueco, wob.EXHAUSTION_MIN + 5) is True
    assert fam._clock_window_is_full([None] * 40, 30) is False


def test_d3_en_una_corrida_real_hay_minutos_que_se_rehusan_y_la_celda_dice_por_que(sesion):
    """No es una guarda vacua: sobre material real hay minutos en los que la palabra dependería del soporte."""
    ses = sesion(**ESFUERZO)
    for _ in range(6):
        ses.order("Reassess in 30 minutes.")
    testigo = ses.enc.shadow.work_of_breathing_witness()
    dependientes = tuple(testigo.get("support_dependent_minutes") or ())
    assert len(dependientes) > 20, dependientes
    assert "the core receives none of the three" in str(testigo.get("support_dependent_because"))
    # El minuto rehusado no trae palabra, y la celda **dice por qué**, que no es «no viajó».
    minuto = max(dependientes)
    assert minuto not in ses.work_of_breathing_words()
    celda = _celdas(ses, minuto)["work_of_breathing"]
    assert celda["value"] is None and celda["provenance"] == bedside.NOT_PRODUCED
    assert "exhaustion clock" in str(celda["unavailable_because"])
    assert str(celda["unavailable_because"]) != bedside.LABELS_MISSING
    assert bedside.presentation_problems(ses.panel(minuto)["cells"]) == []
    # Y un minuto anterior, con la ventana incompleta, **sí** la trae.
    anterior = min(dependientes) - 1
    assert _celdas(ses, anterior)["work_of_breathing"]["value"] in wob.LEVELS


def test_d4_una_orden_que_mueve_la_carga_sin_destino_en_el_nucleo_rehusa_la_corrida_entera(sesion):
    """Medido: la dobutamina se ejecuta en el motor, separa la carga de la circulación y el núcleo no recibe nada."""
    ses = sesion(**ESFUERZO)
    ses.order("Reassess in 10 minutes.")
    ses.order("Start dobutamine at 5 mcg/kg/min.")
    ses.order("Reassess in 10 minutes.")
    estado = dict(ses.enc.state.get("family_state") or {})
    assert float(estado.get("dobutamine_effect") or 0) > 0
    assert float(estado["respiratory_load"]) < float(estado["circulation"]), "el alivio separa las dos"
    testigo = ses.enc.shadow.work_of_breathing_witness()
    assert testigo["by_minute"] == {} and "dobutamine" in str(testigo["refused"])
    assert ses.work_of_breathing_words() == {}
    celda = _celdas(ses)["work_of_breathing"]
    assert celda["value"] is None and celda["provenance"] == bedside.NOT_PRODUCED
    assert bedside.presentation_problems(ses.panel()["cells"]) == []


def test_d5_una_familia_cuya_carga_no_esta_medida_se_rehusa_por_su_nombre():
    """La capa no se extiende sola a las otras once: lo declarado es una familia y lo dice."""
    assert fam.WOB_LOAD_IS_THE_CIRCULATION == ("gi_bleed",)
    testigo = fam.work_of_breathing_witness_from_runner(None, case_id="acs_54m_inferior", family="acs")
    assert testigo["by_minute"] == {} and "is not measured as a quantity the core computes" in testigo["refused"]
    sin_corredor = fam.work_of_breathing_witness_from_runner(None, case_id=CASOS[0], family="gi_bleed")
    assert sin_corredor["by_minute"] == {} and "could not be rebuilt" in sin_corredor["refused"]


# == e · lo que NO cambió: ni el canal del distrés, ni las cifras, ni la sala =====================================

def test_e1_los_cuatro_mecanismos_del_canal_de_distres_siguen_ausentes(sesion):
    """Esta etapa **no** escribe el canal, **no** declara sus lectores y **no** inventa la regla del núcleo."""
    ses = sesion()
    for texto in ("Reassess in 20 minutes.", "Transfuse 2 units of packed red cells.", "Reassess in 20 minutes."):
        ses.order(texto)
    corredor = ses.enc.shadow.runner
    assert corredor.anchors.arrival_respiratory_distress == 0.0
    trayectoria, _anclas, _perfil = fam.replay_trajectory(corredor.replay_input().to_dict()["scenario"])
    assert {round(float(estado.aux.respiratory_distress), 9) for estado in trayectoria.states} == {0.0}
    assert getattr(corredor.profile, "distress_to_respiratory_drive_gain") is None
    assert getattr(corredor.profile, "distress_to_sympathetic_gain") is None
    assert "no WOB mapping exists" in (ROOT / "clinical_core" / "respiratory_distress.py").read_text(encoding="utf-8")
    assert "DistressChange" not in (ROOT / "runtime_shadow_families.py").read_text(encoding="utf-8")


def test_e2_el_denominador_no_se_movio_y_lo_gobernado_entero_tampoco(sesion):
    """La regla del mandato: no forzar las cifras. La palabra entra por la regla fijada, **no** por lo gobernado."""
    cobertura = bedside.coverage()
    assert cobertura["fields"] == 17 and cobertura["sustained"] == 9
    ses = sesion(**{**ESFUERZO, **SOPORTE})
    ses.order("Reassess in 20 minutes.")
    panel = ses.panel()
    assert panel["fields"] == 17
    assert panel["governed_now"] == 9, "una etiqueta no puede mover esta cifra"
    assert panel["governed_now_including_pinned_labels"] == 10
    assert panel["with_no_core_quantity_at_all"] == []


def test_e3_la_palabra_del_nucleo_puede_no_ser_la_de_la_sala_y_se_declara(sesion):
    """El hallazgo que no se esconde: en una corrida larga sin tratar las dos palabras **se separan**."""
    ses = sesion(**ESFUERZO)
    for _ in range(4):
        ses.order("Reassess in 30 minutes.")
    sala = str((ses.enc.state.get("observable") or {}).get("work_of_breathing"))
    palabras = ses.work_of_breathing_words()
    nucleo = palabras[max(palabras)]["work_of_breathing"]
    assert sala == wob.EXHAUSTED, sala
    assert nucleo != sala, "si dejan de separarse, esta medición caduca y hay que rehacerla"
    # La causa está medida y **declarada por el propio repositorio**: la divergencia de `V_ml_eq`.
    divergencias = [registro for minuto in (getattr(ses.enc.shadow, "minutes", []) or [])
                    for registro in (minuto.divergences or ()) if getattr(registro, "variable", None) == "V_ml_eq"]
    assert divergencias, "la divergencia del volumen es la causa, y el golden ya la declara"
    assert all("PARTIALLY_EXPLAINED" in str(getattr(registro, "status", "")) for registro in divergencias)
    estado = dict(ses.enc.state.get("family_state") or {})
    assert float(estado["circulation"]) > float(palabras[max(palabras)]["respiratory_load"])


def test_e4_lo_que_viaja_dentro_del_dato_dice_lo_que_esto_no_es(sesion):
    """Ni autoridad, ni validación clínica, ni una respuesta a la decisión docente que queda abierta."""
    ses = sesion(**ESFUERZO)
    ses.order("Reassess in 20 minutes.")
    testigo = ses.enc.shadow.work_of_breathing_witness()
    for frase in ("not certified", "not clinically validated", "no resident sees it"):
        assert frase in testigo["is_not"], frase
    assert "S-3" in testigo["open_question"] and "TD-453" in testigo["open_question"]
    assert "aux.respiratory_distress" in testigo["open_question"]
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
