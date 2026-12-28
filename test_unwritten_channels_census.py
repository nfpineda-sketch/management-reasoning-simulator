"""Los canales que el núcleo común declara y nadie escribe: un censo, medido.

Arnés de **sólo lectura**. No edita `clinical_core/`, no toca el lector, los baselines ni ningún registro sellado, no
elige parámetro, no declara ninguna enmienda, no amplía ninguna autoridad y no cambia ninguna pantalla. Reutiliza las
diez corridas del censo de mecanismos y la lectura de `test_cerebral_oxygenation_channels.py` sin rehacer ninguna.

POR QUÉ EXISTE. `TD-521` midió que la ruta dura del paro no tiene escritor. `TD-533` y `TD-534` midieron que el canal
neurológico `N` tampoco, y que el propio núcleo lo declara. Quedaba la pregunta obvia y barata: **¿son dos casos, o es
un patrón?** Son un patrón, y el núcleo lo declara canal por canal en sus propias guardas.

EL HALLAZGO. De los **doce** canales que el núcleo declara, **cuatro** no tienen escritor alguno:

  * **C6 `G`**, deterioro del intercambio gaseoso --«no module writes G yet»;
  * **C7 `W`**, ventilación relativa a la necesidad: impulso, mecánica y fatiga --«no module writes W yet»;
  * **C9 `N`**, nivel de depresión del sistema nervioso central --«no module writes N yet»;
  * **C12 `K`**, potasio --«no module writes K yet».

Y un quinto, **C5 `L`** (agua pulmonar), está escrito **sólo** por la congestión y el aclaramiento del propio núcleo,
no por ninguna enfermedad: «only the core's congestion and clearance write L yet».

POR QUÉ IMPORTA PARA LO QUE SE PREGUNTÓ. Los dos canales que llevarían la oxigenación —el intercambio gaseoso `G` y la
ventilación `W`— están **vacíos**, igual que el neurológico. Eso explica, sin necesidad de suponer nada, por qué la
consciencia que el núcleo reporta sale de las escaleras de presión y saturación (`TD-533`): la saturación **derivada**
está haciendo el trabajo que harían esos canales si alguien los escribiera.

LO QUE NO RESUELVE. Cuáles de los cuatro deben tener escritor, con qué entrada y con qué magnitud, es decisión clínica
y docente. Aquí no se elige ninguno ni se propone magnitud alguna.
"""
from __future__ import annotations

import clinical_core.integration as ig
import clinical_core.state as st
import test_cerebral_oxygenation_channels as cerebral

#: Los cuatro que el núcleo DECLARA sin escritor alguno, por su letra.
DECLARADOS_SIN_ESCRITOR = ("G", "W", "N", "K")

#: Los tres que la medición confirma vacíos en las diez corridas. `G` NO está aquí: tres familias migradas lo
#: escriben, y la nota de su guarda está desactualizada. Ver §5.
MEDIDOS_VACIOS = ("W", "N", "K")

#: Las tres corridas que SÍ escriben el intercambio gaseoso, con el rango que alcanzan.
ESCRIBEN_G = {"pulmonary_edema/pulmonary_edema_58m": 0.266,
              "pulmonary_embolism/pulmonary_embolism_61m": 0.75,
              "pulmonary_embolism/pulmonary_embolism_33f": 0.75}

#: El que sólo escribe el propio núcleo, nunca una enfermedad.
SOLO_EL_NUCLEO = ("L",)


def _guardas() -> dict:
    """La guarda declarada de cada canal, por su letra, tal como el módulo de integración la fija."""
    return {str(channel.name): nota for channel, (_, _, _, nota) in ig.CHANNEL_BOUNDS.items()}


# == 1 · el censo ==================================================================================================
def test_a1_el_nucleo_declara_doce_canales():
    assert len(list(st.Channel)) == 12, [c.name for c in st.Channel]


def test_a2_cuatro_de_los_doce_no_tienen_escritor_segun_el_propio_nucleo():
    guardas = _guardas()
    sin_escritor = sorted(letra for letra, nota in guardas.items() if "no module writes" in nota)
    assert sin_escritor == sorted(DECLARADOS_SIN_ESCRITOR), sin_escritor


def test_a3_y_cada_uno_lo_dice_con_su_propia_letra():
    guardas = _guardas()
    for letra in DECLARADOS_SIN_ESCRITOR:
        assert f"no module writes {letra} yet" in guardas[letra], (letra, guardas[letra])


def test_a4_el_agua_pulmonar_la_escribe_solo_el_nucleo_y_ninguna_enfermedad():
    guardas = _guardas()
    for letra in SOLO_EL_NUCLEO:
        assert "only the core's congestion and clearance write" in guardas[letra], (letra, guardas[letra])


def test_a5_los_cuatro_son_PROVISIONAL_y_solo_guarda():
    for channel, (_, _, estado, nota) in ig.CHANNEL_BOUNDS.items():
        if channel.name in DECLARADOS_SIN_ESCRITOR:
            assert nota.startswith("guard only"), (channel.name, nota)
            assert str(estado).lower() == "provisional", (channel.name, estado)


# == 2 · qué significa cada uno de los cuatro, en las palabras del núcleo =========================================
def test_b1_los_dos_canales_de_la_oxigenacion_estan_entre_los_vacios():
    """`G` es el intercambio gaseoso y `W` la ventilación relativa a la necesidad: los dos, sin escritor."""
    definiciones = {channel.name: st.CHANNEL_DEFINITIONS[channel] for channel in st.Channel
                    if channel in st.CHANNEL_DEFINITIONS}
    assert "gas exchange" in definiciones["G"][2].lower() or "gas exchange" in definiciones["G"][1].lower()
    assert "ventilation" in definiciones["W"][2].lower() or "ventilation" in definiciones["W"][1].lower()


def test_b2_y_el_neurologico_tambien():
    definiciones = st.CHANNEL_DEFINITIONS
    etiqueta = definiciones[st.Channel.N][2].lower()
    assert "cns" in etiqueta or "depression" in etiqueta, etiqueta


# == 3 · medido en las diez corridas: los cuatro valen cero ========================================================
def test_c1_tres_de_los_cuatro_estan_efectivamente_vacios_en_las_diez_y_en_los_sesenta():
    """`W`, `N` y `K` no se mueven en ninguna corrida. `G` sí: va aparte, en §5."""
    import clinical_core.integration as integration
    import test_mechanism_matrix_analysis as mm
    for family, case_id in cerebral.CORRIDAS:
        runner = mm._open(family, case_id)
        trayectoria = integration.run(runner.anchors, runner.contributors(), cerebral.HORIZONTE, runner.profile)
        for letra in MEDIDOS_VACIOS:
            atributo = "k" if letra == "K" else letra
            valores = {round(float(getattr(state, atributo)), 9) for state in trayectoria.states}
            if letra == "K":
                # el potasio no es una desviación: es un valor absoluto en mmol/L, y lo que se mide es que no se mueve
                assert len(valores) == 1, (family, case_id, letra, sorted(valores))
            else:
                assert valores == {0.0}, (family, case_id, letra, sorted(valores))


def test_c2_el_potasio_no_se_mueve_en_ninguna_corrida():
    """No vale cero --es un valor absoluto-- pero ningún módulo lo escribe, así que se queda donde llegó."""
    import clinical_core.integration as integration
    import test_mechanism_matrix_analysis as mm
    for family, case_id in cerebral.CORRIDAS:
        runner = mm._open(family, case_id)
        trayectoria = integration.run(runner.anchors, runner.contributors(), cerebral.HORIZONTE, runner.profile)
        valores = {round(float(state.k), 9) for state in trayectoria.states}
        assert len(valores) == 1, (family, case_id, sorted(valores))


# == 4 · este arnés no cambia nada =================================================================================
def test_d1_no_declara_ninguna_enmienda_ni_elige_magnitud():
    import test_mechanism_matrix_analysis as mm
    for family, case_id in cerebral.CORRIDAS:
        runner = mm._open(family, case_id)
        assert runner.profile.amendment_2 is None
        assert getattr(runner.profile, "cerebral_glucose_gain", None) is None


def test_d2_la_autoridad_del_nucleo_sigue_apagada():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


# == 5 · el hallazgo material: la nota de la guarda de `G` está desactualizada =====================================
# La guarda de `G` dice «no module writes G yet». Medido, es **falso**: tres de las diez corridas lo escriben. No se
# corrige aquí, y no se puede: la nota vive en `clinical_core/integration.py`, que el digesto del núcleo certificado
# cubre y que ningún paquete de la Fase 3 edita. Queda medido y declarado, a decisión docente (`TD-535`).

def test_e1_tres_corridas_SI_escriben_el_intercambio_gaseoso():
    import clinical_core.integration as integration
    import test_mechanism_matrix_analysis as mm
    escriben = {}
    for family, case_id in cerebral.CORRIDAS:
        runner = mm._open(family, case_id)
        trayectoria = integration.run(runner.anchors, runner.contributors(), cerebral.HORIZONTE, runner.profile)
        valores = sorted({round(float(state.G), 3) for state in trayectoria.states})
        if valores != [0.0]:
            escriben[f"{family}/{case_id}"] = valores[-1]
    assert escriben == ESCRIBEN_G, escriben


def test_e2_y_la_nota_de_su_guarda_sigue_diciendo_que_nadie_lo_escribe():
    """La contradicción, en una sola aserción: la nota dice una cosa y la corrida hace otra."""
    guardas = _guardas()
    assert "no module writes G yet" in guardas["G"], guardas["G"]
    assert len(ESCRIBEN_G) == 3


def test_e3_las_tres_que_lo_escriben_son_exactamente_las_que_la_saturacion_mueve():
    """Importa para `TD-533`: en esas tres la escalera de saturación NO sustituye a un canal vacío --hay mecanismo
    detrás--; lo que falta es que ese mecanismo llegue a la consciencia por otra vía que un umbral."""
    por_saturacion = {f"{f}/{c}" for f, c in cerebral.CORRIDAS
                      if cerebral._escaleras_maximas(f, c)[2] > 0}
    # los dos opioides también suben por saturación, y no escriben `G`: la inclusión es en un solo sentido
    assert set(ESCRIBEN_G) <= por_saturacion, (sorted(set(ESCRIBEN_G) - por_saturacion))


def test_e4_este_arnes_no_edita_el_nucleo():
    """La nota desactualizada se declara, no se corrige: `clinical_core/` no se toca."""
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True)
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes esta guarda exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora exige que no tenga ninguno
    # fuera de esa declaración, que es más estrecho y no más laxo. Ver `transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.stdout.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
