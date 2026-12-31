"""`TD-558`: trauma y cólico renal, medidos antes de construirles nada, y el candidato que uno de los dos sí admite.

Lo que protege: que el déficit de volumen de llegada que **el caso declara** entre por la casilla que el núcleo ya
tiene y no por una invención; que la frontera de arresto exista y que ninguna trayectoria produzca más sangre perdida
que la que el paciente tiene; que el único parámetro de esta capa no cambie el signo de ninguna respuesta clínica; y
que lo que el cólico renal necesita quede **medido y declarado** en vez de construido a ojo.

Lo que no protege: ninguna magnitud está elegida ni calibrada, ningún adaptador está registrado, ninguna pantalla lee
nada de esto, el motor heredado sigue siendo la única autoridad y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
Sólo lectura: este arnés no escribe ningún registro.
"""
from __future__ import annotations

import pytest

import clinical_cases as cc
import clinical_core.derived as dv
import phase6_mechanisms.haemorrhage as hm
import trauma_hemorrhage as legacy

PERFIL = dv.DEFAULT_PROFILE
LIMB = "trauma_limb_hemorrhage_27m"
CHEST = "trauma_hemothorax_41m"
COLIC = "renal_colic_34m"
PYELO = "obstructive_pyelonephritis_58f"


def caso(case_id):
    familia = "renal_colic" if case_id in (COLIC, PYELO) else "trauma"
    return next(v for v in cc.FAMILIES[familia]["variants"] if v["id"] == case_id)


def fuente(case_id):
    return list(hm.declared_sources(caso(case_id)))[0]


# -- A. el número es del caso, no de esta capa --------------------------------------------------------------------
@pytest.mark.parametrize("case_id,esperado", [(LIMB, 0.14), (CHEST, 0.16)])
def test_a1_el_deficit_de_llegada_lo_declara_el_caso(case_id, esperado):
    """La entrada que `TD-176` halló ausente en la hemorragia digestiva: aquí el caso SÍ la escribe."""
    assert hm.declared_deficit_fraction(caso(case_id)) == esperado


@pytest.mark.parametrize("case_id", [COLIC, PYELO])
def test_a2_un_caso_que_no_lo_declara_no_recibe_uno_inventado(case_id):
    """Ni un valor por omisión ni una estimación: `None` es `None`."""
    assert hm.declared_deficit_fraction(caso(case_id)) is None
    with pytest.raises(ValueError, match="no se inventa"):
        hm.deficit_course(caso(case_id))


def test_a3_cada_numero_dice_de_donde_viene_y_solo_uno_es_de_aqui():
    de_aqui = [clave for clave, texto in hm.PROVENANCE.items() if "DE ESTA CAPA" in texto]
    assert de_aqui == ["ml_eq_per_ml_lost"]
    assert hm.ML_EQ_PER_ML_LOST == 1.0 and 1.0 in hm.SENSITIVITY_WITNESSES
    # y el techo de la pérdida se LEE del motor heredado, no se copia: copiarlo permitiría que se desviara
    assert hm.bleed_ml_per_min_max() == max(legacy.BLEED_ML_PER_MIN.values())


# -- B. la casilla del núcleo que nadie leía ----------------------------------------------------------------------
def test_b1_el_nucleo_tiene_la_casilla_y_su_propia_documentacion_dice_que_nadie_la_lee():
    """El punto de partida, citado del núcleo y no de la memoria: la casilla existe y está sin lector."""
    import pathlib
    texto = " ".join(pathlib.Path("clinical_core/state.py").read_text(encoding="utf-8").split())
    assert "the arrival volume deficit is explicit; no mechanism reads it yet" in texto


def test_b2_el_lector_candidato_rellena_la_casilla_desde_el_caso_y_apagado_no_toca_nada():
    import clinical_core.state as st
    adaptador = __import__("runtime_shadow_families").adapter_for("gi_bleed")
    # `TD-960`: aqui iba `adaptador.witness` --el `classmethod`, SIN llamar--, que no es un punto ni un
    # adaptador. `anchors()` no leia el punto, asi que corria en verde. El punto comprometido da las MISMAS
    # anclas, medido byte a byte antes de tocarlo.
    anclas = adaptador.anchors("gi_bleed_57m", __import__("runtime_shadow_families").COMMITTED)
    assert anclas.reference_preload_fraction is None            # hoy nadie la declara
    mismo = hm.anchors_with_the_declared_deficit(anclas, caso(LIMB), PERFIL, enabled=False)
    assert mismo is anclas                                      # apagado: EL MISMO objeto, no una copia igual
    con = hm.anchors_with_the_declared_deficit(anclas, caso(LIMB), PERFIL, enabled=True)
    assert con is not anclas and con.reference_preload_fraction is not None
    assert con.declared["reference_preload_fraction"] == hm.DECLARED_SOURCE
    assert isinstance(con, st.Anchors)


def test_b3_el_euvolemico_queda_POR_ENCIMA_de_la_llegada_en_la_curva():
    """Un paciente que llega con déficit tiene que sentarse MÁS ABAJO que su propio euvolémico. Signo, no magnitud."""
    adaptador = __import__("runtime_shadow_families").adapter_for("gi_bleed")
    # `TD-960`: aqui iba `adaptador.witness` --el `classmethod`, SIN llamar--, que no es un punto ni un
    # adaptador. `anchors()` no leia el punto, asi que corria en verde. El punto comprometido da las MISMAS
    # anclas, medido byte a byte antes de tocarlo.
    anclas = adaptador.anchors("gi_bleed_57m", __import__("runtime_shadow_families").COMMITTED)
    llegada = dv.arrival_preload(anclas, PERFIL)
    for case_id in (LIMB, CHEST):
        referencia = hm.reference_preload_fraction(llegada, hm.declared_deficit_fraction(caso(case_id)), PERFIL)
        assert referencia > llegada, case_id
        assert referencia < 1.0


def test_b4_es_la_inversa_EXACTA_de_la_cuenta_del_nucleo_y_no_una_aproximacion():
    """Si el núcleo vuelve a calcular el déficit desde la referencia, sale el número del caso."""
    import dataclasses
    adaptador = __import__("runtime_shadow_families").adapter_for("gi_bleed")
    # `TD-960`: aqui iba `adaptador.witness` --el `classmethod`, SIN llamar--, que no es un punto ni un
    # adaptador. `anchors()` no leia el punto, asi que corria en verde. El punto comprometido da las MISMAS
    # anclas, medido byte a byte antes de tocarlo.
    anclas = adaptador.anchors("gi_bleed_57m", __import__("runtime_shadow_families").COMMITTED)
    for case_id in (LIMB, CHEST):
        con = hm.anchors_with_the_declared_deficit(anclas, caso(case_id), PERFIL, enabled=True)
        devuelto = dv.arrival_volume_deficit(con, PERFIL)
        assert devuelto == pytest.approx(hm.deficit_ml(hm.declared_deficit_fraction(caso(case_id))), rel=1e-9)
        assert dataclasses.replace(con, reference_preload_fraction=None,
                                   declared=anclas.declared) == anclas       # no cambia NADA más


# -- C. la frontera de arresto: ningún estado contradictorio ------------------------------------------------------
def test_c1_ninguna_trayectoria_pierde_mas_sangre_que_la_que_el_paciente_tiene():
    """El defecto que esta capa encontró en sí misma: sin frontera, el déficit sin tratar llegaba a 1,88."""
    for case_id in (LIMB, CHEST):
        for kw in ({}, {"blood_units_at": {10: 2}}, {"crystalloid_at": {5: 1000}}, {"txa_at": 2}):
            curso = hm.deficit_course(caso(case_id), minutes=240, **kw)
            # el minuto que cruza el umbral se registra entero, así que el pico lo alcanza o lo pasa por UN minuto
            # de pérdida, nunca más: lo que la frontera impide es que la serie siga después.
            un_minuto = hm.bleed_ml_per_min_max() / legacy.BLOOD_VOLUME_ML
            assert curso.peak <= legacy.ARREST_DEFICIT_FRACTION + un_minuto, (case_id, kw, curso.peak)
            assert max(curso.fraction) < 1.0


def test_c2_la_frontera_es_un_minuto_nombrado_y_la_serie_se_detiene_ahi():
    curso = hm.deficit_course(caso(LIMB), minutes=240)
    assert curso.arrests and curso.arrest_at == curso.minutes[-1]
    assert curso.fraction[-1] >= legacy.ARREST_DEFICIT_FRACTION
    controlado = hm.deficit_course(caso(LIMB), minutes=240, controlled_at=5, control_source="external")
    assert controlado.arrests is False and controlado.arrest_at is None


# -- D. lo que cambia el desenlace, medido y no declarado ----------------------------------------------------------
def test_d1_en_la_hemorragia_externa_SOLO_el_control_de_la_fuente_evita_el_arresto():
    """El punto docente del caso, salido de los números declarados y no de una regla escrita para producirlo."""
    sin_tratar = hm.deficit_course(caso(LIMB), minutes=120)
    solo_sangre = hm.deficit_course(caso(LIMB), minutes=120, blood_units_at={10: 2})
    solo_cristaloide = hm.deficit_course(caso(LIMB), minutes=120, crystalloid_at={5: 1000})
    solo_txa = hm.deficit_course(caso(LIMB), minutes=120, txa_at=2)
    control = hm.deficit_course(caso(LIMB), minutes=120, controlled_at=5, control_source="external")
    assert sin_tratar.arrest_at == 13
    # ninguno de los tres sin control evita el arresto: sólo lo retrasan, y poco
    for curso, minuto in ((solo_sangre, 17), (solo_cristaloide, 15), (solo_txa, 14)):
        assert curso.arrest_at == minuto
    assert control.arrests is False


def test_d2_en_el_hemotorax_NINGUN_manejo_de_la_hora_evita_el_arresto():
    """HALLAZGO MATERIAL, abierto a decisión docente, no suavizado.

    Con el residual que el motor heredado declara para el tórax (0,55: «un drenaje vacía el tórax; no cierra el
    vaso»), el control al minuto 5 **todavía** llega al arresto en el minuto 41, y el control con dos unidades de
    sangre lo lleva sólo al 57. Es decir: dentro de la hora modelada este caso **no tiene ningún manejo que evite el
    arresto**. O eso es correcto —el caso dice que termina en un quirófano— o el residual es una magnitud que necesita
    revisión docente. Esta prueba lo deja medido; no lo arregla.
    """
    sin_tratar = hm.deficit_course(caso(CHEST), minutes=120)
    control = hm.deficit_course(caso(CHEST), minutes=120, controlled_at=5, control_source="thoracic")
    con_sangre = hm.deficit_course(caso(CHEST), minutes=120, controlled_at=5, control_source="thoracic",
                                   blood_units_at={10: 2})
    assert (sin_tratar.arrest_at, control.arrest_at, con_sangre.arrest_at) == (25, 41, 57)
    assert all(c.arrests for c in (sin_tratar, control, con_sangre))
    assert legacy.RESIDUAL_AFTER_CONTROL["thoracic"] == 0.55      # el número que lo produce, nombrado


def test_d3_el_control_de_una_fuente_que_el_motor_no_conoce_falla_cerrado():
    with pytest.raises(ValueError, match="no representada"):
        hm.loss_ml_per_min({"retroperitoneal": 1.0})


def test_d4_la_sangre_y_el_cristaloide_no_cuestan_lo_mismo_contra_un_deficit():
    """La razón por la que el motor heredado no resta ambos de `circulation`: una repone y el otro llena."""
    assert hm.replacement_ml(blood_units=1) == 300.0
    assert hm.replacement_ml(crystalloid_ml=1000) == 300.0        # 1000 mL de cristaloide = 1 unidad de sangre
    assert legacy.CRYSTALLOID_REPLACEMENT_FRACTION == 0.30


# -- E. sensibilidad: el único parámetro de esta capa ---------------------------------------------------------------
@pytest.mark.parametrize("case_id", [LIMB, CHEST])
def test_e1_el_unico_parametro_no_cambia_el_signo_de_ninguna_respuesta(case_id):
    adaptador = __import__("runtime_shadow_families").adapter_for("gi_bleed")
    # `TD-960`: aqui iba `adaptador.witness` --el `classmethod`, SIN llamar--, que no es un punto ni un
    # adaptador. `anchors()` no leia el punto, asi que corria en verde. El punto comprometido da las MISMAS
    # anclas, medido byte a byte antes de tocarlo.
    anclas = adaptador.anchors("gi_bleed_57m", __import__("runtime_shadow_families").COMMITTED)
    llegada = dv.arrival_preload(anclas, PERFIL)
    medido = hm.sensitivity(caso(case_id), PERFIL, llegada)
    assert medido["declared"] and medido["monotonic"] and medido["all_above_arrival"]
    assert len(medido["witnesses"]) == 3


def test_e2_la_sensibilidad_de_un_caso_que_no_declara_dice_que_no_declara():
    assert hm.sensitivity(caso(COLIC), PERFIL, 0.5) == {"declared": False}


# -- F. cólico renal: lo que falta NO es fisiología ------------------------------------------------------------------
def test_f1_el_colico_no_complicado_no_se_deteriora_y_eso_es_a_proposito():
    """Medido en el propio motor: su rama no tiene paso. No es un hueco; es la decisión clínica del caso."""
    import pathlib
    texto = pathlib.Path("family_engine.py").read_text(encoding="utf-8")
    bloque = texto.split('elif family == "renal_colic":', 1)[1].split("elif family ==", 1)[0]
    assert "An uncomplicated colic does not" in bloque and "deteriorate" in bloque
    assert "if renal.get(\"infected\"):" in bloque                 # TODO el paso vive dentro de esa condición
    assert bloque.count("f[\"circulation\"]") == 1                  # y es uno solo


def test_f2_en_la_hora_modelada_el_antibiotico_de_la_obstruccion_NO_HACE_NADA():
    """HALLAZGO MATERIAL, la misma forma que `TD-352` en el edema: el tratamiento no es observable en el encuentro.

    El motor declara que el antibiótico empieza a los 60 minutos de darlo (`elapsed_abx < 60` → efecto 0). Un
    encuentro de 60 minutos no alcanza ese umbral **ni dándolo en el minuto 0**. Y aun en su máximo —la exposición
    está topada en 1— el efecto es 0,0022 contra un empeoramiento de 0,0032: el tratamiento **frena el curso y no lo
    da vuelta**, que es lo que el propio comentario del motor dice que el caso pide ver. Lo que esta familia necesita
    no es fisiología nueva: es un desenlace del control de la fuente que el motor **nunca produce** («a referral is
    recorded, never its result»).
    """
    import pathlib
    texto = pathlib.Path("family_engine.py").read_text(encoding="utf-8")
    bloque = texto.split('elif family == "renal_colic":', 1)[1].split("elif family ==", 1)[0]
    assert "elapsed_abx < 60" in bloque                            # el retraso de inicio
    assert ".0032 - antibiotic_effect" in bloque                   # el empeoramiento
    assert ".0022" in bloque                                       # el techo del efecto
    assert 0.0022 < 0.0032                                         # nunca lo da vuelta
    assert "a referral is recorded," in bloque and "never its result" in bloque  # el desenlace que falta


def test_f3_la_obstruccion_es_una_sepsis_con_fuente_y_el_nucleo_YA_tiene_esa_via():
    """Antes de construir: la vía febril/distributiva ya está migrada, así que el cólico no abre una familia nueva."""
    import phase5_families.febrile_infection as fi
    import runtime_shadow_families as rsf
    assert "pneumonia" in rsf.PHASE5_REGISTERED_FAMILIES         # la vía febril, ya migrada
    assert hasattr(fi, "FebrileInfection")
    # y el caso infectado declara exactamente eso y nada más: lado y si está infectado
    engine = dict(caso(PYELO))["engine"]["renal"]
    assert sorted(engine) == ["infected", "side"] and engine["infected"] is True


# -- G. nada de esto alcanza ninguna pantalla ni concede autoridad ----------------------------------------------------
def test_g1_ningun_adaptador_registrado_lee_este_modulo():
    """*[2026-12-31, `TD-1100`: `trauma` **sí** tiene adaptador registrado desde ese ciclo, así que «la familia no
    está registrada» dejó de servir como sustituto de lo que esta prueba dice. Se comprueba lo que dice: que ningún
    módulo de un adaptador registrado **importa** esta capa de mecanismos candidatos. El adaptador del trauma lee la
    sala (`trauma_hemorrhage.py`) y el núcleo, no esta capa, y eso se mide por árbol sintáctico en vez de deducirse
    del registro.]*"""
    import ast
    import importlib
    import pathlib

    import runtime_shadow_families as rsf
    assert "trauma" not in rsf.ADAPTERS and "renal_colic" not in rsf.ADAPTERS   # el registro CERTIFICADO, intacto
    lectores, otras = [], []
    for family, adapter in rsf.REGISTERED_ADAPTERS.items():
        origen = importlib.import_module(type(adapter).__module__).__file__
        arbol = ast.parse(pathlib.Path(origen).read_text(encoding="utf-8"))
        nombres = set()
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                nombres.update(a.name for a in nodo.names)
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                nombres.add(nodo.module)
        if any(n == "phase6_mechanisms.haemorrhage" or n.startswith("phase6_mechanisms.haemorrhage.")
               for n in nombres):
            lectores.append((family, origen))
        if any(n.startswith("phase6_mechanisms") for n in nombres):
            otras.append((family, sorted(n for n in nombres if n.startswith("phase6_mechanisms"))))
    assert lectores == [], lectores
    # *[Hallazgo PREVIO que el sustituto anterior escondía: **sí** hay un adaptador registrado que lee OTRO módulo de
    #  esta capa --`phase5_families.bradycardia` importa `phase6_mechanisms.bradycardia`, `.consciousness` y `.membrane_excitability`,
    #  y lo declara en su propia cabecera--. No es de este módulo y no lo cierra esta prueba, pero se deja medido en
    #  vez de quedar tapado: antes la prueba sólo miraba si la familia estaba registrada.]*
    assert otras == [("bradycardia", ["phase6_mechanisms.bradycardia", "phase6_mechanisms.consciousness",
                                      "phase6_mechanisms.membrane_excitability"])], otras
    # y el control en la otra dirección: este arnés sí la lee, que es lo que lo hace un arnés de sólo desarrollo
    assert "phase6_mechanisms.haemorrhage" in pathlib.Path(__file__).read_text(encoding="utf-8")


def test_g2_la_aplicacion_no_importa_la_capa_de_mecanismos_candidatos():
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path("app.py").read_text(encoding="utf-8"))
    nombres = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres.update(a.name for a in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            nombres.add(nodo.module)
    assert not any(n.startswith("phase6_mechanisms") for n in nombres)


def test_g3_la_autoridad_en_tiempo_de_ejecucion_sigue_apagada():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
