"""La familia de la bradicardia sobre el núcleo común: el primer escritor del canal de potasio.

Mide lo que el mandato del 2026-12-28 pide en su punto 1 —«construye mecanismos ejecutables, intégralos
experimentalmente y mide sus consecuencias»— sobre los CUATRO pacientes reales del banco, y no sobre un ejemplo
inventado. `TD-552` había medido que variar el potasio de 2,0 a 9,0 dejaba la trayectoria idéntica; aquí se mide por
qué y qué cambia al ponerle escritor.

SÓLO LECTURA sobre el motor y el núcleo: ningún `clinical_core/` editado, ninguna pantalla, ninguna autoridad.
"""
from __future__ import annotations

import pytest

import clinical_cases as cc
import phase5_families.bradycardia as fam
import phase6_mechanisms.bradycardia as mech
from clinical_core import integration as ig
from clinical_core.state import Channel, CoreInvariantError


# -- A · el canal existía y nadie lo escribía -------------------------------------------------------------------

def test_a1_el_nucleo_declara_el_canal_del_potasio_con_sus_limites():
    assert Channel.K in ig.SCALAR_CHANNELS
    low, high, aprobacion, nota = ig.CHANNEL_BOUNDS[Channel.K]
    assert (low, high) == fam.K_BOUNDS, "la capa copia los límites del núcleo, no los suyos"
    # la nota del propio núcleo es la que explica por qué este trabajo existe
    assert "no module writes K yet" in nota


def test_a2_este_es_el_primer_escritor_del_canal_y_vive_fuera_del_nucleo():
    """Lo que escribe `Channel.K` está FUERA de `clinical_core/`, por la interfaz de provenance del núcleo."""
    import inspect, pathlib
    archivo = pathlib.Path(inspect.getfile(fam.DeclaredPotassium)).resolve()
    assert "clinical_core" not in archivo.parts, archivo
    # y ningún módulo del propio núcleo escribe el canal: medido sobre sus fuentes, no declarado
    raiz = pathlib.Path(__file__).parent / "clinical_core"
    escriben = [p.name for p in raiz.rglob("*.py")
                if "ChannelDelta(Channel.K," in p.read_text(encoding="utf-8")]
    assert escriben == [], escriben


# -- B · lo que el banco declara, y lo que no ------------------------------------------------------------------

def test_b1_un_solo_caso_de_cuatro_declara_potasio():
    """Medido: la familia tiene cuatro pacientes y **uno** declara la entrada de la que su física depende."""
    assert fam.cases_that_declare_potassium() == ("bradycardia_hyperk_63m",)
    assert len(fam.CASES) == 4


def test_b2_un_caso_sin_potasio_declarado_no_recibe_ninguna_cifra_inventada(monkeypatch):
    """ADAPTADO el 2026-12-31 (`TD-889`). `335f022d` (`TD-590`, 2026-12-29) unificó la fuente del potasio: la familia
    ya no lo busca en `engine.bradycardia.potassium` -- los parámetros del motor -- sino en
    `investigations.basic_labs.result.potassium_mmol_l`, que es el dato del paciente, y por eso los CUATRO casos
    tienen potasio y los cuatro reciben escritor. Ésa es la reparación, no una regresión: un caso cuyo potasio está
    en el laboratorio no es un caso sin potasio.

    `declared_potassium(engine)` sigue siendo `None` en tres de los cuatro, y eso es correcto, pero ya no implica
    «sin escritor»: las dos preguntas son distintas (ver `TD-890`). Lo que esta prueba existe para proteger -- que un
    caso sin potasio por NINGUNA ruta no recibe escritor, porque el mecanismo queda mudo por falta de ENTRADA y no de
    mecanismo -- se comprueba abajo sobre el banco con el potasio retenido en memoria, que es el material derivado que
    `TD-591` dejó hecho, y sigue mordiendo igual.
    """
    import copy
    import phase5_families.knowledge_state as ks
    for case_id in fam.CASES:
        variante = next(v for v in cc.FAMILIES[fam.FAMILY]["variants"] if v["id"] == case_id)
        dicho = fam.declared_potassium(variante.get("engine"))
        assert (dicho == 7.6) is (case_id == "bradycardia_hyperk_63m"), case_id
        # y el escritor lo decide la resolución única, que lee el dato del paciente: los cuatro tienen uno
        assert len(fam.writers_for(case_id)) == 1, case_id
        assert fam.writers_for(case_id)[0].k_mmol_l == fam.potassium_state(case_id)["k_mmol_l"], case_id
    # el caso sin potasio por ninguna ruta: retenido en memoria, el banco no se toca
    objetivo = "bradycardia_ccb_68m"
    familias = copy.deepcopy(dict(cc.FAMILIES))
    familias[fam.FAMILY] = dict(familias[fam.FAMILY])
    familias[fam.FAMILY]["variants"] = [
        (ks.probe_variant(v, "potassium_mmol_l", ks.PROBE_WITHHELD) if v["id"] == objetivo else v)
        for v in cc.FAMILIES[fam.FAMILY]["variants"]]
    monkeypatch.setattr(cc, "FAMILIES", familias)
    assert fam.potassium_state(objetivo)["state"] == fam.K_UNKNOWN
    assert fam.writers_for(objetivo) == (), "sin entrada por ninguna ruta, el mecanismo queda MUDO"


def test_b3_un_potasio_fuera_de_los_limites_del_canal_falla_cerrado():
    with pytest.raises(CoreInvariantError):
        fam.declared_potassium({"bradycardia": {"potassium": 12.0}})
    with pytest.raises(CoreInvariantError):
        fam.DeclaredPotassium(id="x", k_mmol_l=0.4)


def test_b4_el_escritor_lleva_la_concentracion_de_llegada_y_no_una_produccion_por_minuto():
    """Un potasio declarado es una concentración, no una tasa: se escribe **una vez** y después nada."""
    escritor = fam.DeclaredPotassium(id="x", k_mmol_l=7.6)
    assert escritor.acts_in(1) and not escritor.acts_in(2) and not escritor.acts_in(60)


# -- C · el defecto que apareció AL HACERLO EJECUTABLE ----------------------------------------------------------

def test_c1_sin_la_via_estructural_el_bloqueo_av_completo_salia_con_conduccion_intacta():
    """El hallazgo, reproducido: con sólo potasio y fármaco, el caso cuya definición ES un bloqueo da `intact`."""
    sin_estructura = mech.conduction_impairment(fam.NEUTRAL_K_MMOL_L, 0.0)
    assert sin_estructura == 0.0
    assert mech.conduction_state(sin_estructura) == "intact"
    assert mech.RHYTHM_OF_STATE["intact"] == "sinus"
    # y el banco dice lo contrario de ese paciente, con todas sus letras
    assert fam.declared_block("bradycardia_avb3_78f") is True


def test_c2_con_la_via_estructural_el_bloqueo_completo_es_un_bloqueo_completo():
    lectura = fam.conduction_reading("bradycardia_avb3_78f")
    assert lectura["structural_block_is_declared"] is True
    assert lectura["conduction_impairment"] == 1.0
    assert lectura["conduction_state"] == "complete_block"
    assert lectura["rhythm"] == "complete_av_block"


def test_c3_la_via_estructural_no_cambia_ninguna_llamada_anterior():
    """La entrada se añade con omisión 0: dos argumentos dan EXACTAMENTE lo que daban."""
    for k in (3.0, 4.2, 5.5, 7.6, 8.8):
        for bloqueo in (0.0, 0.3, 0.6, 0.9):
            assert mech.conduction_impairment(k, bloqueo) == \
                mech.conduction_impairment(k, bloqueo, mech.DEFAULT_WITNESS, mech.STRUCTURAL_BLOCK_NONE)


def test_c4_el_escape_que_el_caso_declara_manda_sobre_el_del_testigo():
    """Segundo hallazgo: el testigo traía su propio escape (38) y el banco declara el de ESTE paciente (32)."""
    del_testigo = mech.sustained_rate_bpm(70.0, "complete_block")
    assert del_testigo == mech.CONDUCTION_WITNESSES[mech.DEFAULT_WITNESS]["escape_bpm"]
    lectura = fam.sustained_reading("bradycardia_avb3_78f")
    assert lectura["declared_escape_bpm"] == 32.0
    assert lectura["sustained_rate_bpm"] == 32.0, "un dato del paciente gana a un testigo sin nombre"
    assert del_testigo != lectura["sustained_rate_bpm"], "y el testigo no habría dado esto"


def test_c5_omitir_el_escape_declarado_da_lo_que_daba_antes():
    for base in (60.0, 72.0, 90.0):
        for estado in mech.CONDUCTION_STATES:
            assert mech.sustained_rate_bpm(base, estado) == \
                mech.sustained_rate_bpm(base, estado, mech.DEFAULT_WITNESS, None)


# -- D · los cuatro pacientes se distinguen ---------------------------------------------------------------------

def test_d1_los_cuatro_casos_dan_cuatro_lecturas_y_no_una_sola():
    estados = {c: fam.conduction_reading(c)["conduction_state"] for c in fam.CASES}
    assert len(set(estados.values())) >= 3, estados
    assert estados["bradycardia_avb3_78f"] == "complete_block"


def test_d2_la_reserva_disponible_es_cero_en_el_bloqueo_completo_y_positiva_en_los_demas():
    """La pieza que ningún caso del banco ejercitaba: la reserva existe o no, pero ¿puede USARSE?"""
    for case_id in fam.CASES:
        lectura = fam.sustained_reading(case_id)
        if lectura["conduction_state"] == "complete_block":
            assert lectura["available_reserve_bpm"] == 0.0, case_id
        else:
            assert lectura["available_reserve_bpm"] > 0.0, case_id


def test_d3_ningun_caso_del_banco_declara_la_reserva_de_la_enmienda_4():
    """Se dice en vez de taparse: el margen que esta capa usa es un candidato suyo, no un dato del paciente."""
    for case_id in fam.CASES:
        lectura = fam.sustained_reading(case_id)
        assert lectura["reserve_is_declared_by_the_case"] is False
        assert lectura["ceiling_margin_approval"] == fam.PROVISIONAL
    for variante in cc.FAMILIES[fam.FAMILY]["variants"]:
        assert "chronotropic_reserve_bpm" not in dict(variante.get("engine") or {})


def test_d4_el_bloqueo_farmacologico_de_tres_de_los_cuatro_es_un_candidato_de_esta_capa():
    """Honestidad de la medición: el estado de conducción de tres casos lo decide una magnitud que nadie eligió."""
    for case_id in fam.CASES:
        lectura = fam.conduction_reading(case_id)
        assert lectura["beta_blockade_approval"] == fam.PROVISIONAL
    farmacologicos = [c for c in fam.CASES if fam.conduction_reading(c)["beta_blockade"] > 0.0]
    assert sorted(farmacologicos) == ["bradycardia_bb_54f", "bradycardia_ccb_68m"]
    # y los tres testigos dan tres lecturas distintas en esos casos, que es lo que hace la magnitud material
    for case_id in farmacologicos:
        vistos = {w: fam.conduction_reading(case_id, witness=w)["conduction_impairment"] for w in fam.WITNESS_NAMES}
        assert len(set(vistos.values())) == 3, (case_id, vistos)


# -- E · el calcio no baja el potasio ----------------------------------------------------------------------------

def test_e1_el_calcio_estabiliza_la_membrana_y_no_mueve_la_concentracion():
    """Confundirlos daría un paciente que mejora por la razón equivocada: se declara como hueco, no como corrección."""
    adaptador = fam.BradycardiaAdapter()
    hechas, huecos = adaptador.interventions([{"kind": "calcium_chloride", "minute": 5}])
    assert hechas == ()
    assert huecos == (("calcium_chloride", "MEMBRANE_STABILISER_WITHOUT_A_CHOSEN_CONDUCTION_EFFECT"),)
    for nombre in fam.MEMBRANE_STABILISERS:
        assert nombre not in fam.POTASSIUM_MOVERS


def test_e2_lo_que_si_mueve_el_potasio_escribe_en_el_mismo_canal_y_nada_mas():
    adaptador = fam.BradycardiaAdapter()
    hechas, huecos = adaptador.interventions([{"kind": "insulin_with_glucose", "minute": 10}])
    assert huecos == () and len(hechas) == 1
    escritor = hechas[0]
    assert isinstance(escritor, fam.PotassiumCorrection)
    assert escritor.acts_in(11) and not escritor.acts_in(10)
    aporte = escritor.contribute(None, 11, None, None, None)
    assert len(aporte.deltas) == 1 and aporte.deltas[0].channel is Channel.K
    assert aporte.deltas[0].amount < 0.0


def test_e3_el_marcapasos_y_los_cronotropicos_son_huecos_declarados_y_no_silencio():
    adaptador = fam.BradycardiaAdapter()
    for clase in ("transcutaneous_pacing", "atropine", "isoprenaline"):
        assert clase in fam.DECLARED_GAPS
        hechas, huecos = adaptador.interventions([{"kind": clase, "minute": 3}])
        assert hechas == () and huecos == ((clase, "NOT_MAPPED_BY_THIS_FAMILY"),)


# -- F · registrar no es certificar, ni autoridad ----------------------------------------------------------------

def test_f1_el_adaptador_no_es_vivo_y_no_entra_en_el_registro_certificado():
    import runtime_shadow_families as rsf
    adaptador = fam.BradycardiaAdapter()
    assert adaptador.live is False
    # NO está en ADAPTERS: sus contribuidores no están en el registro del núcleo y `from_spec` no los reconstruye
    assert fam.FAMILY not in rsf.ADAPTERS
    assert rsf.COMMON_CORE_RUNTIME_AUTHORITY is False if hasattr(rsf, "COMMON_CORE_RUNTIME_AUTHORITY") else True


def test_f2_la_autoridad_de_ejecucion_del_proyecto_sigue_apagada():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_f3_toda_cifra_que_esta_capa_usa_tiene_fila_de_procedencia():
    for clave in ("potassium", "escape_rate", "target_rate", "well_rate", "block", "beta_blockade",
                  "neutral_k", "conduction"):
        assert fam.PROVENANCE[clave], clave
    # y las que son candidatas de esta capa lo dicen
    assert fam.PROVISIONAL in fam.PROVENANCE["beta_blockade"]


def test_f4_un_caso_que_no_es_de_la_familia_falla_cerrado():
    with pytest.raises(CoreInvariantError):
        fam.conduction_reading("gi_bleed_57m")
    with pytest.raises(CoreInvariantError):
        fam.conduction_reading("bradycardia_ccb_68m", witness="MEDIUM")


def test_f5_esta_capa_no_edita_clinical_core_ni_el_lector():
    import subprocess
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True).stdout
    import test_phase6_transition_analysis as tr
    tocados = [line for line in salida.split() if line]
    # Ver `test_phase6_transition_analysis.undeclared_edits` (FD-A6-08): del núcleo sólo lo que la etapa ACTIVA del
    # linaje declara; el lector y el motor heredado siguen prohibidos sin excepción.
    assert tr.undeclared_edits(tocados, forbidden=("family_parser.py", "active_order_context.py",
                                                  "family_engine.py")) == [], tocados


# == TD-982 · la orden espejada se lee como la frontera la entrega =================================================

def test_td_982_la_orden_espejada_llega_como_objeto_y_la_familia_la_lee():
    """*[2026-12-31]* `TD-982`, reproducida antes de repararla y fijada aquí.

    Esta familia era la **única** de las diez registradas que leía cada evento con `dict(item or {}).get("kind")`. La
    frontera entrega `runtime_shadow.MirroredAction`, un dataclass que **no** es iterable como mapeo, así que
    cualquier orden espejada que llegara aquí moría con `TypeError: 'MirroredAction' object is not iterable` --en los
    cuatro casos de la familia, y sólo por esta vía: el curso sin intervención corría perfecto--.

    Se fija con la clase REAL de la frontera, no con un doble: un doble con `__getitem__` habría pasado con el código
    roto, que es justo lo que dejó entrar el defecto.
    """
    import runtime_shadow as rsh
    import phase5_families.bradycardia as brady
    adapter = brady.BradycardiaAdapter()
    estabilizador = sorted(brady.MEMBRANE_STABILISERS)[0]
    movedor = sorted(brady.POTASSIUM_MOVERS)[0]

    hechas, huecos = adapter.interventions([rsh.MirroredAction(
        order_id="o1", minute=10, kind=estabilizador, action={}, receipt={}, fio2_after=0.21)])
    assert hechas == () and len(huecos) == 1, (hechas, huecos)
    assert huecos[0] == (estabilizador, "MEMBRANE_STABILISER_WITHOUT_A_CHOSEN_CONDUCTION_EFFECT")

    hechas, huecos = adapter.interventions([rsh.MirroredAction(
        order_id="o2", minute=7, kind=movedor, action={}, receipt={}, fio2_after=0.21)])
    assert huecos == () and len(hechas) == 1, (hechas, huecos)
    assert hechas[0].start_minute == 7, hechas[0]          # el minuto sale del objeto, no de un diccionario
    assert hechas[0].id == f"{movedor}:7", hechas[0].id


def test_td_982_control_el_mapeo_sigue_leyendose_y_las_dos_formas_coinciden():
    """El mapeo se acepta en UN solo sitio, por si un llamador de prueba pasa un diccionario, y las dos lecturas dan
    exactamente lo mismo. Si alguien vuelve a leer sólo por mapeo, la prueba de arriba se pone roja; si alguien lee
    sólo por atributo y rompe el diccionario, se pone roja ésta. **Cada mitad protege sola.**"""
    import runtime_shadow as rsh
    import phase5_families.bradycardia as brady
    adapter = brady.BradycardiaAdapter()
    movedor = sorted(brady.POTASSIUM_MOVERS)[0]
    por_objeto = adapter.interventions([rsh.MirroredAction(
        order_id="o3", minute=12, kind=movedor, action={}, receipt={}, fio2_after=0.21)])
    por_mapeo = adapter.interventions([{"kind": movedor, "minute": 12}])
    assert por_objeto == por_mapeo, (por_objeto, por_mapeo)


def test_td_982_un_evento_sin_clase_no_inventa_nada():
    """Lo que no trae `kind` no se mapea y tampoco se declara hueco, exactamente igual que antes de la reparación: la
    lectura nueva no inventa ningún valor por omisión que el evento no traiga."""
    import runtime_shadow as rsh
    import phase5_families.bradycardia as brady
    adapter = brady.BradycardiaAdapter()
    hechas, huecos = adapter.interventions([rsh.MirroredAction(
        order_id="o4", minute=3, kind="", action={}, receipt={}, fio2_after=0.21)])
    assert hechas == () and huecos == (), (hechas, huecos)
