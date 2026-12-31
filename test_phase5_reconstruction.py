"""La reconstrucción y la serialización de las familias de la Fase 5, por el punto de extensión del núcleo.

Punto 5 del mandato del 2026-12-28. `TD-549` dejó medido que `from_spec` no conocía los tipos de las tres familias;
esto comprueba que ahora sí, **sin** deserializador paralelo y **sin** editar `clinical_core/`.
"""
from __future__ import annotations

import dataclasses

import pytest

import phase5_families.distributive as di
import phase5_families.edema_support as ed
import phase5_families.bradycardia as bc
import phase5_families.febrile_infection as fe
import phase5_families.hypoglycaemia as hy
import phase5_families.trauma_haemorrhage as tr
from phase5_families import reconstruction as rc

#: Un ejemplar válido de cada tipo, con los valores que las pruebas de cada familia ya usan.
MUESTRAS = (
    di.AnaphylacticReaction("p5-a", 1.0, 1.0, 0.03, 0.55, 0.16, 0.14, 0.955),
    di.IntramuscularAdrenaline("p5-b", 5),
    di.AdrenalineVasoconstrictorSupport("p5-c", 5, 0.4, 0.14, 0.955),
    hy.GlycaemicFall("p5-d", 0.08),
    hy.DextroseBolus("p5-e", 0, 25.0, 4.0, 10.0),
    fe.FebrileInfection("p5-f", 39.1, 37.5, 1.0, 0.25),
    fe.Antipyretic("p5-g", 10),
    #: La ventilación no invasiva **exige** sus tres magnitudes: ningún valor está aprobado, así que las
    #: declara la corrida. Aquí son valores de prueba, no una elección.
    ed.NonInvasiveVentilation("p5-h", 5, 1.3, 4.0, 6.0),
    #: El potasio DECLARADO por el caso: 7,6 es el valor que el banco declara en `bradycardia_hyperk_63m`, no un valor
    #: elegido aquí, y la distinción entre conocido, desconocido y normal se conserva —este tipo sólo existe cuando el
    #: caso declara una concentración, y no hay un ejemplar «normal por omisión»—.
    bc.DeclaredPotassium("p5-i", 7.6),
    #: La corrección por una intervención. 0,05 mmol/min durante 30 es un valor de prueba del ida y vuelta, no una
    #: cinética aprobada; el calcio, que es el caso que importa, declara 0,0 porque estabiliza y no baja el potasio.
    bc.PotassiumCorrection("p5-j", 10, 0.05, 30),
    #: El trauma (`TD-1100`). Las tres cifras son de la sala y no de aquí: la tasa de la fuente externa, su residual
    #: tras el control y la reducción del ácido tranexámico. El ida y vuelta pasa por mapeos, que es lo que esta
    #: familia añade al formato y la razón por la que conviene medirlo.
    tr.TraumaHaemorrhage("p5-k", {"external": 145.0}, {"external": 0.0}, {"tourniquet": 1.0}, 0.12, 180),
    tr.HaemorrhageControl("p5-l", 4, "external", "tourniquet"),
    tr.TranexamicAcid("p5-m", 6),
)


# == A · el defecto de TD-549 está cerrado ======================================================================
def test_a1_los_ocho_tipos_estan_en_el_registro_del_nucleo():
    r = rc.reconstruction_report()
    assert r["missing"] == () and r["unexpected"] == ()
    assert len(r["registered"]) == len(rc.DECLARED_TYPES) == 13


def test_a2_y_estan_en_el_registro_del_propio_nucleo_no_en_uno_aparte():
    from clinical_core.integration import _REGISTRY
    rc.ensure_registered()
    for tipo in rc.DECLARED_TYPES:
        assert tipo in _REGISTRY, tipo


def test_a3_el_nucleo_los_reconstruye_por_su_propia_from_spec():
    """La prueba que `TD-549` no podía pasar: `ProvenanceError: no contributor type 'p5_anaphylactic_reaction'`."""
    from clinical_core.integration import from_spec as core_from_spec
    rc.ensure_registered()
    for m in MUESTRAS:
        assert core_from_spec(m.to_spec()) == m, m.type_name


# == B · la ida y vuelta, tipo por tipo =========================================================================
@pytest.mark.parametrize("muestra", MUESTRAS, ids=lambda m: m.type_name)
def test_b1_ida_y_vuelta_devuelve_un_igual_del_mismo_tipo(muestra):
    vuelta = rc.round_trip(muestra)
    assert vuelta == muestra
    assert type(vuelta) is type(muestra)


@pytest.mark.parametrize("muestra", MUESTRAS, ids=lambda m: m.type_name)
def test_b2_todos_los_campos_sobreviven_incluidos_los_opcionales(muestra):
    vuelta = rc.round_trip(muestra)
    for campo in dataclasses.fields(muestra):
        assert getattr(vuelta, campo.name) == getattr(muestra, campo.name), campo.name


@pytest.mark.parametrize("muestra", MUESTRAS, ids=lambda m: m.type_name)
def test_b3_la_serializacion_es_estable_en_dos_vueltas(muestra):
    """Si la segunda vuelta difiriera, el formato no sería un punto fijo y un registro histórico no se podría
    reconstruir dos veces igual."""
    assert rc.round_trip(rc.round_trip(muestra)).to_spec() == muestra.to_spec()


def test_b4_los_campos_opcionales_nulos_tambien_vuelven_nulos():
    # `NonInvasiveVentilation` falla cerrado si sus tres magnitudes no se declaran: eso no es un opcional nulo, es una
    # magnitud que ningún valor tiene aprobada, y por eso aquí sólo se comprueba `stop_minute`.
    """`None` no es 0 y una vuelta que lo convirtiera cambiaría la física: `stop_minute=None` es «no se detiene»."""
    m = hy.GlycaemicFall("p5-d", 0.08)
    assert m.stop_minute is None
    assert rc.round_trip(m).stop_minute is None
    nvi = ed.NonInvasiveVentilation("p5-h", 5, 1.3, 4.0, 6.0)
    assert nvi.stop_minute is None
    assert rc.round_trip(nvi).stop_minute is None


# == C · la reconstrucción vale para la trayectoria, no sólo para el objeto =====================================
def test_c1_una_trayectoria_reconstruida_es_identica_canal_por_canal():
    """Lo que de verdad significa «reconstruir»: el mismo curso, no sólo objetos iguales."""
    import runtime_shadow_families as fam
    from clinical_core import integration as ig
    adaptador = fam.adapter_for("hypoglycemia")
    caso = sorted(adaptador.cases)[0]
    # *[2026-12-31, `TD-961`]* Aquí iba `punto = adaptador.witness`, que en esta familia **no** es una fábrica sino el
    # NOMBRE de su testigo (`'CENTER_REFERENCE'`, una cadena), y se entregaba a `anchors` y a `profile` como si fuera
    # el nombre del punto. No lo es. Corría en verde porque la coerción lo convertía en el punto medio antes de que la
    # regla lo viera y porque `profile()` de esta familia no lee el punto. Medido en el árbol base antes de tocarlo:
    # con el nombre del testigo y con el punto comprometido, los 61 estados son **idénticos**.
    punto = fam.COMMITTED
    anclas = adaptador.anchors(caso, punto)
    perfil = adaptador.profile(punto)
    originales = (hy.GlycaemicFall("p5-d", 0.08),)
    reconstruidos = tuple(rc.round_trip(c) for c in originales)
    a = ig.run(anclas, originales, 60, perfil)
    b = ig.run(anclas, reconstruidos, 60, perfil)
    assert len(a.states) == len(b.states)
    for x, y in zip(a.states, b.states):
        assert x == y, x.minute


# == D · sin arquitectura paralela ==============================================================================
def test_d1_no_hay_un_segundo_deserializador():
    """El módulo delega: si reimplementara el formato, un cambio del núcleo lo dejaría en silencio desincronizado."""
    import inspect
    fuente = inspect.getsource(rc.from_spec)
    assert "core_from_spec" in fuente
    assert "_REGISTRY[" not in fuente and "cls(**" not in fuente


def test_d2_la_serializacion_es_la_del_nucleo_tal_cual():
    import inspect
    assert "to_spec" in inspect.getsource(rc.round_trip)
    for m in MUESTRAS:
        assert type(m).to_spec is type(MUESTRAS[0]).to_spec        # la heredada del núcleo, no una propia
    from clinical_core.integration import Contributor
    assert type(MUESTRAS[0]).to_spec is Contributor.to_spec


def test_d3_el_mecanismo_es_el_decorador_publico_del_nucleo_y_tiene_precedente():
    assert rc.PROVENANCE["mechanism"].startswith("THE_CORES_OWN_PUBLIC_register")
    assert rc.PROVENANCE["core_edited"] == "NO"
    import runtime_tone_support as ts
    from clinical_core.integration import _REGISTRY
    assert _REGISTRY[ts.NorepinephrineRateHistory.type_name] is ts.NorepinephrineRateHistory


def test_d4_es_borrable_el_dia_que_una_familia_se_promueva():
    assert "LOSES_ITS_CONTENT" in rc.PROVENANCE["removable"]


def test_d5_clinical_core_no_se_edito():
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
# == E · lo que la inscripción NO cambia ========================================================================
def test_e1_la_autoridad_no_se_movio():
    """Inscribir un tipo no concede nada: los tres adaptadores siguen sin autoridad y el interruptor global en False."""
    import runtime_shadow_families as fam
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        assert fam.adapter_for(familia).live is False, familia
    import family_engine  # noqa: F401
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_e2_los_tipos_del_nucleo_siguen_siendo_los_suyos():
    """La inscripción añade; no sustituye ni pisa un tipo del núcleo."""
    from clinical_core.integration import _REGISTRY
    rc.ensure_registered()
    propios = {k: v for k, v in _REGISTRY.items() if not k.startswith("p5_")}
    assert "norepinephrine" in propios
    for clave, clase in propios.items():
        assert clase.type_name == clave, clave
