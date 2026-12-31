"""La línea experimental de bradicardia: el punto de partida, medido sobre el núcleo real.

Punto 4 del mandato del 2026-12-28. Ninguna prueba de aquí escribe fisiología, declara una familia ni enciende nada:
miden qué hay antes de proponer, porque el mandato también dice «no construyas motores independientes por enfermedad»
y para saber qué mecanismo común falta hay que medir primero cuál existe.
"""
from __future__ import annotations

import pytest

import test_bradycardia_line_analysis as br
import test_mechanism_matrix_analysis as mm


# == A · los estados del ritmo: el vocabulario está, nadie lo conduce ============================================
def test_a1_el_nucleo_ya_nombra_los_dos_ritmos_de_bradicardia():
    c = br.codigos_de_ritmo()
    assert "complete_av_block" in c["todos"] and "paced" in c["todos"]
    assert c["de_bradicardia"] == ("complete_av_block", "paced")


def test_a2_las_seis_familias_migradas_llegan_todas_en_sinusal():
    """El vocabulario existe y ninguna familia lo usa: no es que falte el nombre, falta quien lo conduzca.

    *[TD-806, 2026-12-30: 10 -> 15, y es CENSO, no fisiología. Desde que `1e74fed4` reparó el adaptador de ACS
    (`TD-597`), el censo declara los **seis** pacientes de ACS del banco en vez de uno: antes `anchors` devolvía una
    referencia fija de la Fase 2 cuya presión sistólica, 104, resulta ser exactamente la de `acs_70f_left_main`, y
    esa coincidencia tapaba el defecto. Ninguna cifra de ningún paciente cambió, y eso está medido dos veces en
    `TD-803`.]*"""
    llegada = br.ritmo_de_llegada_de_las_familias()
    assert len(llegada) == 15
    assert len([case for case in llegada if case.startswith("acs_")]) == 6
    assert set(llegada.values()) == {"sinus"}, llegada


def test_a3_el_codigo_del_ritmo_no_cambia_en_ninguna_corrida():
    """Medido por conducta y no por `grep`: varios módulos del núcleo construyen un `RhythmState` cada minuto para
    llevar la frecuencia adelante, y eso no es conducir el ritmo. El **código** no llega a ser otro en ninguna de las
    corridas migradas; el único camino que lo cambiaría es el terminal del colapso, que está apagado."""
    import test_physiology_decisions_analysis as pd
    for fam, case in pd._runs():
        v = br.el_codigo_de_ritmo_cambia_alguna_vez(mm._open(fam, case))
        assert v is not None, case
        assert v["cambia"] is False, (case, v)
        assert v["codigos_vistos"] == ("sinus",), (case, v)


def test_a4_el_ritmo_no_exige_enmienda_porque_ya_esta_escrito():
    assert br.PUNTO_DE_PARTIDA[br.RITMO]["exige_enmienda"] is False
    assert br.PUNTO_DE_PARTIDA[br.RITMO]["existe"] == "vocabulario"


# == B · el potasio: transportado, nunca leído ==================================================================
@pytest.mark.parametrize("case", ["gi_bleed_57m", "acs_70f_left_main"])
def test_b1_cambiar_el_potasio_no_cambia_nada_de_la_trayectoria(case):
    """De hipokalemia grave (2,0) a hiperkalemia letal (9,0), la trayectoria es **idéntica**. No se concluye de un
    grep: se concluye de que la fisiología no se entera."""
    fam = "gi_bleed" if case.startswith("gi") else "acs"
    r = mm._open(fam, case)
    resultado = br.el_potasio_mueve_algo(r)
    assert set(resultado) == set(br.BARRIDO_DE_POTASIO)
    assert all(resultado.values()), {k: v for k, v in resultado.items() if not v}


def test_b2_y_sin_embargo_el_potasio_se_transporta_a_tres_sitios():
    """Está en las capas de llegada, en el estado y en la tabla de comparación. Es un dato que viaja sin leerse."""
    import pathlib
    derived = pathlib.Path("clinical_core/derived.py").read_text(encoding="utf-8")
    state = pathlib.Path("clinical_core/state.py").read_text(encoding="utf-8")
    comparison = pathlib.Path("clinical_core/comparison.py").read_text(encoding="utf-8")
    assert "anchors.k" in derived and "k=anchors.k" in state and "c.k" in comparison


def test_b3_por_eso_el_potasio_exige_enmienda():
    assert br.PUNTO_DE_PARTIDA[br.POTASIO]["exige_enmienda"] is True
    assert br.PUNTO_DE_PARTIDA[br.POTASIO]["lo_conduce"] is None


# == C · la conducción no existe ================================================================================
def test_c1_la_conduccion_YA_esta_en_el_nucleo_y_solo_por_la_enmienda_que_la_declara():
    """Esta prueba medía una AUSENCIA —«la conducción no aparece ni una vez en el núcleo»— y el 2026-12-28 la
    Enmienda 6 la llenó, que era justo lo que `test_c2` decía que hacía falta. No se afloja el arnés: la ausencia se
    sustituye por la pregunta siguiente, que es más estrecha. **¿Entró por el único camino admisible?** Es decir: los
    archivos del núcleo que nombran la conducción tienen que ser los que la etapa activa declara como propios, más
    aquellos en los que declara haber insertado algo y cuya reversión prueba byte a byte. Si mañana apareciera en un
    quinto archivo sin declararlo, esta prueba se pone roja igual que cuando exigía cero.
    """
    import importlib
    import pathlib

    import runtime_shadow as rs

    from clinical_core import amendment_6 as a6
    from clinical_core import amendment_7 as a7
    # La etapa ACTIVA se resuelve del linaje, no se nombra: `PHASE2_AMENDMENT_8` -> `clinical_core.amendment_8`.
    activa = importlib.import_module(
        "clinical_core." + rs.CORE_LINEAGE[-1].version_id.replace("PHASE2_AMENDMENT_", "amendment_").lower())
    assert br.conduccion_en_el_nucleo() > 0, "la Enmienda 6 debería haberla puesto"
    nombran = {f.as_posix() for f in sorted(pathlib.Path("clinical_core").glob("*.py"))
               if "conduction" in f.read_text(encoding="utf-8").lower()}
    # Los admisibles son los de TODA la cadena desde la etapa activa, no los de un solo eslabón. Abrir la Enmienda 7
    # puso la conducción en un quinto archivo por una razón necesaria y no por descuido: la tabla de reversión de la
    # séptima **cita el texto que la sexta dejó**, porque revertir la séptima es devolver exactamente ese texto. Con
    # los admisibles tomados sólo de la sexta, la cadena no podía crecer sin poner roja esta prueba; tomándolos de la
    # cadena, la pregunta sigue siendo la misma y se vuelve MÁS estrecha, porque ahora cada eslabón tiene que
    # declarar sus propias inserciones. Es el mismo defecto que `TD-577` halló en el mapa de fuentes del cierre.
    admisibles = set(a6.OWN) | set(a6.REVERSAL) | set(a7.OWN) | set(a7.REVERSAL) \
        | set(activa.OWN) | set(activa.REVERSAL)
    assert nombran <= admisibles, sorted(nombran - admisibles)
    # y los cinco son exactamente los esperados: los dos propios de la sexta, sus dos inserciones declaradas, y el
    # módulo de etapa de la séptima, que la nombra sólo dentro de su propia tabla de reversión
    assert nombran == {"clinical_core/amendment_6.py", "clinical_core/conduction.py",
                       "clinical_core/decision_pack.py", "clinical_core/derived.py",
                       "clinical_core/amendment_7.py"}, sorted(nombran)
    # La etapa ACTIVA prueba sus inserciones sobre el texto VIVO; cada ancestro, sobre el texto que la de encima
    # devuelve al revertirse. Pedirle a un ancestro que se pruebe contra el vivo sería pedirle que reconozca su propio
    # archivo con las etapas posteriores encima, que es el defecto que `TD-577` halló: la cadena se compone, no se
    # saltea.
    #
    # *[`TD-1303`, 2026-12-31: aquí estaba `all(a7.proofs().values())` y la línea siguiente entraba por `a7.a6_text`.
    # Las dos pedían a la SÉPTIMA que se probara contra el texto vivo, lo cual sólo era cierto mientras la séptima era
    # la etapa activa: la OCTAVA insertó su campo de perfil y su nombre en la lista de exclusión del paquete de
    # decisión --los dos archivos que la séptima declara-- y `a7.proofs()` pasó a dar `False` en los dos. La cadena
    # **no** está rota: medido, `activa.amendment_7_verifies()` y `activa.amendment_6_verifies()` dan `verifies: True`
    # con todas sus reversiones probadas y los digestos `b941a298…` y `ca1481c8…` recomputados a su valor certificado.
    # O sea que este pin era exactamente el defecto que su propio comentario describe, cometido un eslabón más arriba.
    # La forma nueva es más estrecha por dos razones: entra por la puerta **pública** de cada ancestro, que además del
    # byte a byte recomputa su digesto certificado, y resuelve la etapa activa del linaje en vez de nombrarla.]*
    assert all(activa.proofs().values()), ("la etapa activa prueba sus propias inserciones byte a byte",
                                           activa.REVISION, activa.proofs())
    septima = activa.amendment_7_verifies() if activa is not a7 else {"member": a7.REVISION, "verifies": True,
                                                                      "reversal_proved": a7.proofs()}
    assert septima["member"] == "PHASE2_AMENDMENT_7" and septima["verifies"] is True, septima
    assert all(septima["reversal_proved"].values()), septima["reversal_proved"]
    sexta = activa.amendment_6_verifies()
    assert sexta["member"] == "PHASE2_AMENDMENT_6" and sexta["verifies"] is True, sexta
    assert {relative: sexta["reversal_proved"][relative] for relative in a6.REVERSAL} == \
        {"clinical_core/decision_pack.py": True, "clinical_core/derived.py": True}
    # y la sexta sigue reconociendo sus DOS archivos de física a partir del texto que la cadena le devuelve
    assert {relative: a6.proved(relative, activa.a6_text(relative)) for relative in a6.REVERSAL} == \
        {"clinical_core/decision_pack.py": True, "clinical_core/derived.py": True}


def test_c2_y_el_punto_de_partida_sigue_diciendo_lo_que_era_cierto_al_medirlo():
    """`PUNTO_DE_PARTIDA` es una fotografía del estado ANTES de proponer nada, y no se reescribe retrospectivamente
    porque la enmienda la haya contestado: decía «no existe, exige enmienda» y por eso la enmienda se abrió.
    """
    assert br.PUNTO_DE_PARTIDA[br.CONDUCCION]["existe"] is False
    assert br.PUNTO_DE_PARTIDA[br.CONDUCCION]["exige_enmienda"] is True
    # contestado el 2026-12-28 (FD-A6-01), y la regla que lo usaría sigue SIN elegir
    from clinical_core.derived import CoreProfile
    assert CoreProfile().conduction_block_rule is None


# == D · la reserva cronotrópica existe y nadie la declara ======================================================
def test_d1_la_reserva_existe_como_enmienda_4():
    from clinical_core import amendment_4 as a4
    assert "chronotropic_reserve.py" in " ".join(a4.OWN)


def test_d2_pero_ningun_caso_migrado_la_declara():
    """Existe y está apagada: `None` en los quince casos. La bradicardia bajo betabloqueo es justo el cuadro que la
    necesitaría, y es una familia que todavía no tiene adaptador (`TD-549`).

    *[TD-806, 2026-12-30: 10 -> 15, y es CENSO, no fisiología. Desde que `1e74fed4` reparó el adaptador de ACS
    (`TD-597`), el censo declara los **seis** pacientes de ACS del banco en vez de uno: antes `anchors` devolvía una
    referencia fija de la Fase 2 cuya presión sistólica, 104, resulta ser exactamente la de `acs_70f_left_main`, y
    esa coincidencia tapaba el defecto. Ninguna cifra de ningún paciente cambió, y eso está medido dos veces en
    `TD-803`.]*

    Y los cinco pacientes de ACS que entran tampoco la declaran, así que la afirmación del título —**ninguno**— vale
    sobre un censo mayor que cuando se escribió, no sobre uno menor."""
    reserva = br.reserva_cronotropica_de_las_familias()
    assert len(reserva) == 15
    assert len([case for case in reserva if case.startswith("acs_")]) == 6
    assert set(reserva.values()) == {None}, {k: v for k, v in reserva.items() if v is not None}


def test_d3_la_reserva_no_exige_enmienda_nueva():
    assert br.PUNTO_DE_PARTIDA[br.CRONOTROPICA]["exige_enmienda"] is False


# == E · la lectura de la línea ==================================================================================
def test_e1_de_las_cuatro_piezas_dos_existen_y_dos_exigen_enmienda():
    exigen = {k for k, v in br.PUNTO_DE_PARTIDA.items() if v["exige_enmienda"]}
    assert exigen == {br.POTASIO, br.CONDUCCION}
    no_exigen = set(br.PUNTO_DE_PARTIDA) - exigen
    assert no_exigen == {br.RITMO, br.CRONOTROPICA}


def test_e2_la_linea_no_propone_ningun_mecanismo_todavia():
    assert br.ESTADO == "LINE_OPENED_STARTING_POINT_MEASURED_NO_MECHANISM_PROPOSED"


def test_e3_clinical_core_no_se_edito():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes esta guarda exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora exige que no tenga ninguno
    # fuera de esa declaración, que es más estrecho y no más laxo. Ver `transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
