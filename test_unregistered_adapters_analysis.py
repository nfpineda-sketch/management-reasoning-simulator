"""Los adaptadores escritos que el registro no lleva: qué son, qué cubren y qué cambiaría registrarlos.

Arnés de **sólo lectura**. No registra nada, no edita `clinical_core/`, no toca el lector, los baselines ni ningún
registro sellado, no elige parámetro, no amplía ninguna autoridad y no cambia ninguna pantalla.

POR QUÉ EXISTE. La tabla publicada de prioridades (`docs/PHASE4_FAMILY_PRIORITIES.md` §1) dice «¿adaptador? **no**»
para anafilaxia, hipoglucemia, infección respiratoria, bradicardia, cólico renal y trauma. Medido hoy, para tres de
ellas eso es **falso**: el adaptador existe, está escrito, declara sus casos, su mapeo y sus huecos, y lo único que
le falta es estar en `runtime_shadow_families.ADAPTERS`. La propia consolidación de la hipoglucemia lo dice en su
tabla: «adaptador `hypoglycemia/P5-1D`, **no registrado**».

Así que la pregunta de la cuarta línea del mandato --cómo seguir ampliando las familias sin duplicar mecanismos
fisiológicos-- tiene una respuesta medida y distinta de la que la tabla sugiere: para tres familias no hay que
escribir fisiología ninguna, porque ya está; hay que decidir si el registro las lleva.

LO QUE ESTE ARNÉS MIDE, Y NO SUPONE
  §1  Cuántos adaptadores hay escritos fuera del registro, y cuáles.
  §2  Que ninguno puede conceder autoridad al registrarse: los cuatro declaran `live = False`.
  §3  Qué cubre el mapeo de cada uno y qué declara como hueco, por familia.
  §4  Que `pulmonary_edema` tiene DOS adaptadores y el registro se indexa por familia, así que registrar el segundo
      no lo añade: lo SUSTITUYE. Es el único de los cuatro cuyo registro no es aditivo.
  §5  Qué lee `ADAPTERS` hoy, para que «qué cambiaría registrarlos» sea una lista de lectores y no una impresión.
  §6  Que los casos que cada adaptador certifica son casos del banco, y cuántos del banco quedan fuera.

LO QUE NO RESUELVE. Si el registro debe llevarlos es una decisión docente y de arquitectura, y no se toma aquí: la
consolidación de cada familia declaró expresamente que **no** registraba, y revertir esa frontera en silencio sería
elegir por quien la escribió. Lo que este arnés aporta es el costo y el alcance exactos de esa decisión.
"""
from __future__ import annotations

import importlib

import pytest

import clinical_cases
import runtime_shadow_families as fam

#: Los módulos de la Fase 5 que declaran un adaptador. Se descubren, no se enumeran a mano.
MODULES = ("phase5_families.distributive", "phase5_families.edema_support",
           "phase5_families.febrile_infection", "phase5_families.hypoglycaemia")


def _written() -> dict:
    """Cada adaptador escrito fuera de `runtime_shadow_families`, por su versión."""
    found = {}
    for name in MODULES:
        module = importlib.import_module(name)
        for attribute in dir(module):
            value = getattr(module, attribute)
            if (isinstance(value, type) and issubclass(value, fam.RuntimeFamilyAdapter)
                    and value is not fam.RuntimeFamilyAdapter):
                found[value.version] = (f"{name}.{attribute}", value)
    return found


# -- §1. cuántos hay, y cuáles -------------------------------------------------------------------------------------
def test_a1_hay_cuatro_adaptadores_escritos_fuera_del_registro():
    written = _written()
    assert len(written) == 4, sorted(written)
    assert sorted(written) == ["anaphylaxis/P5-1D", "hypoglycemia/P5-1D", "pneumonia/P5-1F",
                               "pulmonary_edema/P5-1D"]


def test_a2_tres_familias_tienen_adaptador_y_el_registro_no_lo_lleva():
    sin_registrar = sorted(cls.family for _, cls in _written().values() if cls.family not in fam.ADAPTERS)
    assert sin_registrar == ["anaphylaxis", "hypoglycemia", "pneumonia"]


def test_a3_la_tabla_publicada_dice_que_esas_tres_no_tienen_adaptador():
    """`TD-549`, 2026-12-28: **la contradicción quedó resuelta**, y esta prueba la cierra midiendo la resolución.

    El punto de `TD-532` era que la tabla decía «no tiene adaptador» mientras la clase existía escrita. Desde el
    registro del 2026-12-28 la tabla dice «sí» para las tres y las tres están en `REGISTERED_ADAPTERS`, con la
    autoridad de ejecución apagada. Lo que sigue abierto es otra cosa, medida en `test_family_registration.py`:
    sus magnitudes están fuera del digesto del núcleo, así que registrar no las certifica.
    """
    import pathlib

    import runtime_shadow_families as rsf
    tabla = pathlib.Path("docs/PHASE4_FAMILY_PRIORITIES.md").read_text(encoding="utf-8")
    for familia in ("anaphylaxis", "hypoglycemia", "pneumonia"):
        fila = [line for line in tabla.splitlines() if f"`{familia}`" in line]
        assert fila, familia
        assert "| sí |" in fila[0], (familia, fila[0])
        assert familia in rsf.REGISTERED_ADAPTERS, familia
        assert rsf.REGISTERED_ADAPTERS[familia].live is False, familia
        assert familia not in rsf.ADAPTERS, familia
    # y la clase sigue existiendo donde existía, con su versión y sus casos
    escritos = {cls.family for _, cls in _written().values()}
    assert {"anaphylaxis", "hypoglycemia", "pneumonia"} <= escritos


# -- §2. registrarlos no concede autoridad ---------------------------------------------------------------------------
def test_b1_los_cuatro_declaran_live_false():
    for version, (donde, cls) in sorted(_written().items()):
        assert cls.live is False, (version, donde)


def test_b2_los_unicos_adaptadores_vivos_son_dos_y_ninguno_de_los_escritos_lo_seria():
    vivos = sorted(name for name, adapter in fam.ADAPTERS.items() if adapter.live)
    assert vivos == ["gi_bleed", "opioid"], vivos
    # y los cuatro escritos entrarian apagados: `live` es del adaptador, no del registro
    assert not [version for version, (_, cls) in _written().items() if cls.live]


def test_b3_la_autoridad_de_ejecucion_del_nucleo_comun_sigue_apagada():
    """Registrar un adaptador no la toca, y esta prueba lo deja dicho en el mismo sitio."""
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


# -- §3. qué cubre cada mapeo ------------------------------------------------------------------------------------
def test_c1_cada_adaptador_declara_su_mapeo_y_sus_huecos():
    esperado = {"anaphylaxis/P5-1D": (3, 6), "hypoglycemia/P5-1D": (2, 7),
                "pneumonia/P5-1F": (3, 4), "pulmonary_edema/P5-1D": (1, 6)}
    medido = {version: (len(cls.maps), len(cls.gaps_declared)) for version, (_, cls) in _written().items()}
    assert medido == esperado, medido


def test_c2_cada_hueco_declarado_dice_por_que_lo_es():
    for version, (donde, cls) in sorted(_written().items()):
        for accion, motivo in cls.gaps_declared.items():
            assert isinstance(motivo, str) and motivo.strip(), (version, accion, donde)


def test_c3_ninguna_accion_esta_a_la_vez_mapeada_y_declarada_hueco():
    for version, (_, cls) in sorted(_written().items()):
        mapeadas = {item[0] if isinstance(item, (tuple, list)) else item for item in cls.maps}
        assert not (mapeadas & set(cls.gaps_declared)), version


# -- §4. el edema pulmonar tiene dos, y el registro se indexa por familia ----------------------------------------
def test_d1_registrar_el_segundo_adaptador_del_edema_no_seria_aditivo():
    """`ADAPTERS` es `{familia: adaptador}`: dos clases con la misma familia no caben, la segunda sustituye."""
    escritos = [cls for _, cls in _written().values() if cls.family == "pulmonary_edema"]
    assert len(escritos) == 1
    registrado = fam.ADAPTERS["pulmonary_edema"]
    assert registrado.version != escritos[0].version, "son dos adaptadores distintos de la misma familia"
    assert type(registrado) is not escritos[0], "y la clase registrada no es la escrita en la Fase 5"


def test_d2_los_otros_tres_si_serian_aditivos():
    aditivos = sorted(cls.family for _, cls in _written().values() if cls.family not in fam.ADAPTERS)
    assert len(aditivos) == 3 and "pulmonary_edema" not in aditivos


# -- §5. qué lee el registro ---------------------------------------------------------------------------------------
def test_e1_los_lectores_de_adapters_estan_contados_y_no_son_la_pantalla():
    """Para que «qué cambiaría registrarlos» sea una lista de lectores y no una impresión."""
    # *[`TD-1050`, 2026-12-31: antes esto buscaba la **cadena** «ADAPTERS» en el texto del fichero, y eso dejó de
    # medir lo que dice en cuanto otra línea escribió un registro distinto con un nombre parecido: `P10-01/02`
    # parametrizó el dominio de autoridad y `runtime_authority.py` tiene ahora su propio `_DOMAIN_ADAPTERS`, que no
    # es el registro de familias ni lo lee. Un lector del registro se reconoce por **lo que importa y lo que toca**,
    # no por las letras: se lee con AST el acceso `<módulo>.ADAPTERS` y el `from runtime_shadow_families import
    # ADAPTERS`. El falso positivo se comprueba abajo por su nombre, para que la distinción quede medida y no
    # supuesta.]*
    import ast
    import pathlib
    lectores = []
    for ruta in sorted(pathlib.Path(".").glob("*.py")):
        if ruta.name.startswith("test_") or ruta.name == "runtime_shadow_families.py":
            continue
        try:
            arbol = ast.parse(ruta.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError:
            continue
        lee = False
        for node in ast.walk(arbol):
            if isinstance(node, ast.Attribute) and node.attr == "ADAPTERS":
                lee = True
            if isinstance(node, ast.ImportFrom) and node.module == "runtime_shadow_families" \
                    and any(alias.name == "ADAPTERS" for alias in node.names):
                lee = True
        if lee:
            lectores.append(ruta.name)
    assert sorted(lectores) == ["runtime_shadow_evidence.py", "runtime_tone_support.py"], lectores
    # El registro de dominios de la autoridad lleva un nombre parecido y es OTRA cosa: ni importa el registro de
    # familias ni lo indexa. Medido, para que «no es un lector» sea una medición y no una impresión.
    autoridad = ast.parse(pathlib.Path("runtime_authority.py").read_text(encoding="utf-8"))
    assert any(isinstance(node, ast.Name) and node.id == "_DOMAIN_ADAPTERS" for node in ast.walk(autoridad))
    assert not [node for node in ast.walk(autoridad)
                if isinstance(node, ast.Attribute) and node.attr == "ADAPTERS"]
    # Y lo que cada uno hace con el registro, medido, es la respuesta entera a «qué cambiaría registrarlos»:
    #   - `runtime_tone_support` cuenta quién declara el lector del soporte de tono, y HOY no lo declara nadie
    #     --ninguno de los seis registrados y ninguno de los cuatro escritos--, así que registrar no lo mueve;
    #   - `runtime_shadow_evidence` indexa `ADAPTERS["gi_bleed"]` POR NOMBRE, así que una familia nueva en el
    #     registro le es indiferente.
    # Ninguna pantalla lee el registro: la aplicación no aparece en esta lista.
    import runtime_tone_support as rts
    declaran = [name for name, adapter in fam.ADAPTERS.items() if adapter.tone_support_witness is not None]
    assert declaran == [], declaran
    assert rts is not None
    evidencia = pathlib.Path("runtime_shadow_evidence.py").read_text(encoding="utf-8")
    usos = [line.strip() for line in evidencia.splitlines() if "ADAPTERS" in line]
    assert usos and all('ADAPTERS["gi_bleed"]' in line for line in usos), usos


def test_e2_ningun_adaptador_escrito_declara_el_lector_del_tono():
    for version, (_, cls) in sorted(_written().items()):
        assert cls.tone_support_witness is None, version


# -- §6. los casos que certifica cada uno son casos del banco ------------------------------------------------------
def _bank_case_ids(family: str) -> set:
    variantes = (clinical_cases.FAMILIES.get(family) or {}).get("variants") or ()
    found = set()
    for variante in variantes:
        for clave in ("case_id", "id"):
            if variante.get(clave):
                found.add(variante[clave])
    return found


def test_f1_cada_caso_certificado_existe_en_el_banco():
    for version, (donde, cls) in sorted(_written().items()):
        banco = _bank_case_ids(cls.family)
        if not banco:          # la familia no expone sus identificadores por este camino
            continue
        for case_id in cls.cases:
            assert case_id in banco, (version, case_id, sorted(banco), donde)


def test_f2_tres_de_los_cuatro_cubren_su_familia_entera():
    """Medido: las tres familias cuyo registro sería aditivo certifican TODOS sus casos del banco."""
    fuera = {cls.family: sorted(_bank_case_ids(cls.family) - set(cls.cases))
             for _, cls in _written().values() if _bank_case_ids(cls.family)}
    assert fuera == {"anaphylaxis": [], "hypoglycemia": [], "pneumonia": [],
                     "pulmonary_edema": ["pulmonary_edema_75f"]}, fuera


def test_f4_que_mapea_cada_uno_queda_dicho_con_sus_nombres():
    medido = {version: sorted(cls.maps) for version, (_, cls) in _written().items()}
    assert medido == {
        "anaphylaxis/P5-1D": ["epinephrine_im", "fluid", "oxygen"],
        "hypoglycemia/P5-1D": ["dextrose", "oxygen"],
        "pneumonia/P5-1F": ["antipyretic", "fluid", "oxygen"],
        "pulmonary_edema/P5-1D": ["oxygen"],
    }, medido
    # el oxígeno es la única vía que los cuatro comparten: es el mecanismo común que ninguno duplica
    comun = set.intersection(*(set(v) for v in medido.values()))
    assert comun == {"oxygen"}, comun


def test_f3_las_familias_sin_adaptador_escrito_siguen_siendo_tres():
    escritos = {cls.family for _, cls in _written().values()}
    sin_nada = sorted(f for f in clinical_cases.FAMILIES
                      if f not in fam.ADAPTERS and f not in escritos)
    assert sin_nada == ["bradycardia", "renal_colic", "trauma"], sin_nada


# -- §7. lo que este arnés NO hace ---------------------------------------------------------------------------------
def test_g1_este_arnes_no_registra_nada():
    antes = dict(fam.ADAPTERS)
    _written()
    assert dict(fam.ADAPTERS) == antes
    assert sorted(fam.ADAPTERS) == ["acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"]


def test_g2_la_decision_de_registrar_no_se_toma_aqui():
    """Cada consolidación declaró que NO registraba; revertir esa frontera es decisión docente."""
    import pathlib
    for doc, familia in (("docs/PHASE5_HYPOGLYCAEMIA_CONSOLIDATION.md", "hypoglycemia"),):
        texto = pathlib.Path(doc).read_text(encoding="utf-8")
        assert "no registrad" in texto.lower() or "no registró" in texto.lower(), (doc, familia)
