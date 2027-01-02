"""Las OCHO comprobaciones, corridas sobre una sesion real, **con las dos direcciones medidas** (`TD-850`, `TD-864`).

La octava la anade el mandato del 2026-12-31 en su apartado 26: «Demostrar que el mecanismo heredado correspondiente
dejo de gobernar el dominio transferido». No es de un lector sino de un DOMINIO, corre su propia sesion real --la del
laboratorio no sirve, porque el laboratorio se niega a correr en un proceso que nombre una bandera de autoridad-- y
los once sujetos del laboratorio la dispensan con una razon que se mide. Ver `test_effective_substitution.py`.

QUE PROTEGE ESTE ARNES, en una frase: que una pieza del laboratorio no se pueda dar por integrada porque su propio
arnes este verde. El mandato lo exige con estas palabras --«no basta con que pase su arnes aislado»-- y este
repositorio tiene tres casos medidos en los que el arnes verde y la sesion real no decian lo mismo.

LA DISCIPLINA DE CADA PRUEBA. Para cada cruce `sujeto x comprobacion` hay **dos** pruebas: una que exige que la
guarda **no muerda** cuando el eslabon esta, y otra que **rompe el eslabon a proposito** y exige que la guarda lo
diga, nombrando el eslabon. Una guarda que nunca ha fallado no esta probada.

COSTE. La sesion real se abre **una vez** por modulo (`fixture` de alcance `module`), se avanza con dos ordenes que
el lector congelado entiende tal como estan escritas, y las sesenta y tantas lecturas salen de ahi. Las dos cosas
caras --el expediente escrito y la base del intento-- se calculan una vez y se comparten.
"""
from __future__ import annotations

import pathlib

import pytest

import test_real_session_integration_analysis as rsi

RAIZ = pathlib.Path(__file__).resolve().parent


# =================================================================================================================
# la sesion real, abierta una vez
# =================================================================================================================
@pytest.fixture(scope="module")
def probe(tmp_path_factory):
    """UNA sesion real del laboratorio, con las cinco banderas de lectura declaradas en el entorno del PROCESO."""
    almacen = tmp_path_factory.mktemp("real_session_integration")
    parche = pytest.MonkeyPatch()
    try:
        with rsi.open_probe(parche, str(almacen)) as sonda:
            yield sonda
    finally:
        parche.undo()


@pytest.fixture(scope="module")
def medido(probe):
    return rsi.measured(probe)


CRUCES = [(subject.id, check) for subject in rsi.SUBJECTS for check in rsi.COMPROBACIONES]
#: Los cruces que **no** estan dispensados: son los que tienen las dos direcciones.
EXIGIBLES = [(sid, check) for sid, check in CRUCES
             if rsi.SUBJECTS_BY_ID[sid].waiver_of(check) is None]


# =================================================================================================================
# A · la estructura de la primitiva
# =================================================================================================================
def test_a1_las_siete_comprobaciones_del_mandato_estan_declaradas_y_cada_una_tiene_su_funcion():
    """Las ocho que los mandatos enumeran, cada una con lo que demuestra y con su comprobador.

    Las siete anteriores se conservan **en su orden** y la octava va detras: una sucesion declarada no reordena ni
    borra lo que sucede.
    """
    assert rsi.COMPROBACIONES_DE_LAS_SIETE == (rsi.C1_EXISTE, rsi.C2_DATO, rsi.C3_PROCEDENCIA, rsi.C4_SESION,
                                               rsi.C5_ESCRITURA, rsi.C6_PANTALLA, rsi.C7_AUTORIDAD)
    assert rsi.COMPROBACIONES == rsi.COMPROBACIONES_DE_LAS_SIETE + (rsi.C8_SUSTITUCION,)
    assert set(rsi.CHECKERS) == set(rsi.COMPROBACIONES)
    for name in rsi.COMPROBACIONES:
        assert callable(rsi.CHECKERS[name]), name
        assert rsi.QUE_DEMUESTRA[name].strip(), name
    assert "dice que la fisiologia sea correcta" in rsi.QUE_NO_DEMUESTRA


def test_a2_cada_sujeto_declara_lo_que_hace_falta_para_medirlo_y_su_modulo_existe():
    assert len(rsi.SUBJECTS) == len(rsi.SUBJECTS_BY_ID) >= 10
    # Y exactamente UNO de ellos es un dominio transferido: el unico con autoridad viva de desarrollo.
    dominios = [s for s in rsi.SUBJECTS if s.transferred_domain]
    assert [s.id for s in dominios] == ["gi_pressure_domain"], [s.id for s in dominios]
    assert dominios[0].transferred_domain == ("sbp", "dbp", "map") and dominios[0].kind == rsi.TRANSFERRED_DOMAIN
    for subject in rsi.SUBJECTS:
        assert (RAIZ / subject.publisher).is_file(), subject.id
        assert subject.what.strip() and subject.kind in (rsi.LAB_READER, rsi.RECORD_LAYER, rsi.BOUNDARY,
                                                        rsi.TRANSFERRED_DOMAIN)
        if subject.screen:
            modulo, funcion = subject.screen.split("::", 1)
            assert (RAIZ / modulo).is_file(), subject.screen
            assert rsi.calls_in(modulo, funcion, ())["found"], subject.screen
        for field, home in subject.needs:
            assert home in (rsi.DERIVED, rsi.CHANNELS, rsi.PAYLOAD, rsi.RECORD), (subject.id, field, home)


def test_a3_una_dispensa_nunca_cuenta_como_enlazada_y_su_razon_se_mide(probe, medido):
    """`WAIVED` es un tercer veredicto, no un `LINKED` barato, y la razon de cada dispensa se comprueba."""
    assert rsi.WAIVED not in (rsi.LINKED, rsi.BROKEN)
    assert medido["linked"] + medido["waived"] + len(medido["broken"]) == medido["crossings"]
    assert medido["waived"] == len(CRUCES) - len(EXIGIBLES) > 0, "si no hubiera dispensas, esto no mediria nada"
    assert rsi.waiver_problems(probe) == []
    assert rsi.handle_problems(probe) == []


# =================================================================================================================
# B · LA DIRECCION QUE NO MUERDE: los eslabones que hoy estan
# =================================================================================================================
@pytest.mark.parametrize("sid,check", CRUCES, ids=[f"{s}-{c}" for s, c in CRUCES])
def test_b1_cada_cruce_esta_enlazado_o_dispensado_con_razon(medido, sid, check):
    """Cruce por cruce: 70 veredictos, ninguno roto. Es la tabla que el informe publica."""
    fila = medido["reports"][sid]["rows"][check]
    assert fila["verdict"] in (rsi.LINKED, rsi.WAIVED), (sid, check, fila["how"], fila["evidence"])
    assert fila["how"].strip(), (sid, check)


def test_b2_no_hay_ningun_eslabon_roto_y_el_informe_lo_nombraria_si_lo_hubiera(medido):
    assert medido["broken"] == [], medido["broken"]
    for informe in medido["reports"].values():
        assert rsi.problems(informe) == [], informe["subject"]


# =================================================================================================================
# C · LA DIRECCION QUE MUERDE: se rompe el eslabon a proposito, uno por uno
# =================================================================================================================
#: La septima y la OCTAVA tienen su propia prueba de la direccion que muerde (`test_c2`/`test_c3` y `test_f3`), que
#: exige lo mismo que esta y ademas mira su evidencia por dentro. La octava se saca de aqui porque su rompedor abre
#: dos sesiones reales mas, y correrlo dos veces no mide nada nuevo.
_C1_CRUCES = [(s, c) for s, c in EXIGIBLES if c not in (rsi.C7_AUTORIDAD, rsi.C8_SUSTITUCION)]


@pytest.mark.parametrize("sid,check", _C1_CRUCES, ids=[f"{s}-{c}" for s, c in _C1_CRUCES])
def test_c1_romper_el_eslabon_pone_la_guarda_a_hablar(probe, sid, check, monkeypatch):
    """La otra direccion. Se quita UN eslabon y la guarda tiene que decirlo, nombrando cual."""
    subject = rsi.SUBJECTS_BY_ID[sid]
    roto = rsi.breaker_of(check, subject, probe)
    for modulo, nombre, valor in ((roto.patch,) if roto.patch else ()):
        monkeypatch.setattr(modulo, nombre, valor)
    fila = rsi.CHECKERS[check](roto.subject, roto.probe)
    assert fila["verdict"] == rsi.BROKEN, (sid, check, roto.how, fila["evidence"])
    assert roto.expected_in_the_reason in fila["how"], (sid, check, fila["how"])
    informe = {"subject": sid, "rows": {check: fila}}
    assert rsi.problems(informe) and rsi.problems(informe)[0].startswith(f"{rsi.ROTO} {sid}::{check}")


@pytest.mark.parametrize("sid", [s for s, c in EXIGIBLES if c == rsi.C7_AUTORIDAD])
def test_c2_una_autoridad_leida_solo_al_abrir_pone_la_septima_a_hablar(probe, sid, monkeypatch):
    """La septima, por CONDUCTA: con la declaracion congelada en la apertura, la guarda lo dice."""
    subject = rsi.SUBJECTS_BY_ID[sid]
    roto = rsi.breaker_of(rsi.C7_AUTORIDAD, subject, probe)
    modulo, nombre, valor = roto.patch
    monkeypatch.setattr(modulo, nombre, valor)
    fila = rsi.check_authority_persists(roto.subject, roto.probe)
    assert fila["verdict"] == rsi.BROKEN, (sid, fila["evidence"])
    assert roto.expected_in_the_reason in fila["how"], fila["how"]
    assert fila["evidence"]["the_statement_followed"] is False


@pytest.mark.parametrize("sid", [s for s, c in EXIGIBLES if c == rsi.C7_AUTORIDAD])
def test_c3_una_funcion_que_no_consulta_el_lector_vivo_pone_la_septima_a_hablar(sid):
    """La septima, por ESTRUCTURA: una funcion real del arbol que no mira el registro de linaje."""
    roto = rsi.structural_breaker_of(rsi.SUBJECTS_BY_ID[sid])
    fila = rsi.check_authority_persists(roto.subject, roto.probe)
    assert fila["verdict"] == rsi.BROKEN, (sid, fila["evidence"])
    assert roto.expected_in_the_reason in fila["how"], fila["how"]
    assert fila["evidence"]["ast"]["missing"], fila["evidence"]["ast"]


def test_c4_el_rompedor_de_cada_comprobacion_esta_declarado_y_quita_un_solo_eslabon(probe):
    """Que los rompedores existan para las siete, y que cada uno rompa **uno** y deje los demas en pie."""
    for check in rsi.COMPROBACIONES:
        subject = next(s for s in rsi.SUBJECTS if s.waiver_of(check) is None)
        roto = rsi.breaker_of(check, subject, probe)
        assert isinstance(roto, rsi.Broken) and roto.how.strip(), check
        assert roto.expected_in_the_reason.strip(), check


# =================================================================================================================
# D · el defecto que esta capa existe para que no vuelva, medido en su forma exacta
# =================================================================================================================
def test_d1_pasar_las_variables_solo_en_un_diccionario_NO_abre_la_sesion(tmp_path):
    """La mitad del mandato que mas facil es incumplir sin darse cuenta: `LabSession` lee el PROCESO.

    Medido, no supuesto: con las cuatro variables **solo** en el diccionario de `LabSession`, la compuerta las ve
    --por eso la sesion no se niega por configuracion-- y la sombra **no se abre**, porque
    `pilot_acceptance.Encounter` lee `os.environ`. Un arnes que construyera el diccionario estaria probando otra
    cosa, y por eso la sonda usa `monkeypatch.setenv`.
    """
    import candidate_lab
    parche = pytest.MonkeyPatch()
    try:
        with pytest.raises(candidate_lab.LabRefused) as refusal:
            with rsi.open_probe(parche, str(tmp_path), in_the_process=False):
                pass
        assert "the shadow session did not open" in str(refusal.value), str(refusal.value)
    finally:
        parche.undo()


def test_d2_un_observable_derivado_no_esta_entre_los_canales_de_estado(probe):
    """La causa raiz de `TD-850`, fijada: `crt_s` y `consciousness_level` son DERIVADOS, no canales."""
    derivados, canales = probe.derived, probe.channels
    assert derivados and canales
    primero_d = dict(derivados[sorted(derivados)[0]])
    primero_c = dict(canales[sorted(canales)[0]])
    for field in ("crt_s", "consciousness_level"):
        assert primero_d.get(field) is not None, field
        assert field not in primero_c, field
    # Y al reves: un canal de estado no esta entre los derivados.
    for field in ("fio2", "hb"):
        assert primero_c.get(field) is not None, field
        assert field not in primero_d, field


def test_d3_existir_y_ser_alcanzable_son_dos_cosas_y_el_arbol_tiene_las_dos(probe):
    """`TD-446` en dos medidas sobre material real: una pantalla alcanzable y otra que existe y no lo es."""
    alcance = rsi.reaches("app")
    assert "candidate_lab.ui" in alcance, "la pagina del laboratorio deberia ser alcanzable desde la aplicacion"
    assert "clinical_trace_view" in alcance, "la pantalla del Management Trace deberia ser alcanzable"
    # Y el control: el punto de entrada de desarrollo del laboratorio EXISTE y la aplicacion no lo alcanza. Lo dice
    # su propio modulo --«`app.py` no lo importa»--, y aqui se mide en vez de creerse.
    modulo, _funcion = rsi.UNREACHABLE_SCREEN.split("::", 1)
    assert (RAIZ / modulo).is_file(), modulo
    assert rsi.module_of(modulo) not in alcance, modulo


def test_d4_el_cierre_de_esta_capa_es_un_superconjunto_del_publicado_y_converge():
    """La reutilizacion declarada: este cierre resuelve los `import` relativos y el publicado no, asi que lo
    contiene. Y converge: subir el limite diez veces no anade nada."""
    import test_derived_documents_analysis as dd
    mio, publicado = rsi.reaches("app"), dd.cierre_de_importaciones("app", limite=20000)
    assert publicado <= mio, sorted(publicado - mio)
    # El publicado NO ve los `import` relativos, y eso se mide con un caso real del arbol.
    # The ordinary GI route now imports session directly. The bedside
    # submodule still exercises the relative-import-only path.
    assert "candidate_lab.session" in mio and "candidate_lab.session" in publicado
    assert "candidate_lab.bedside" in mio and "candidate_lab.bedside" not in publicado
    assert rsi.reaches("app") == rsi.reaches("app", limit=200000)


# =================================================================================================================
# E · el censo de lectores: un lector nuevo que nadie declare pone esto rojo
# =================================================================================================================
def test_e1_todo_lector_que_la_sesion_pide_a_la_sombra_esta_declarado_en_las_dos_direcciones(medido):
    """Lo que `TD-850` dejo abierto, cerrado: las dos direcciones entre la fuente y la declaracion."""
    censo = medido["census"]
    assert censo["problems"] == [], censo["problems"]
    assert len(censo["asked_of_the_shadow"]) >= 9, censo["asked_of_the_shadow"]
    # Los tres lectores que entraron con P13 y P14 estan, que es el caso que el censo existe para ver.
    for nombre in ("perfusion_labels_witness", "consciousness_word_witness", "tone_support_witness"):
        assert nombre in censo["asked_of_the_shadow"], nombre
        assert nombre in censo["declared_in_subjects"], nombre


def test_e2_un_lector_nuevo_sin_declarar_pone_el_censo_rojo(monkeypatch):
    """La otra direccion del censo: se quita una declaracion y el censo NOMBRA el lector que sobra."""
    sin_el_tono = tuple(s for s in rsi.SUBJECTS if s.id != "tone_support")
    monkeypatch.setattr(rsi, "SUBJECTS", sin_el_tono)
    censo = rsi.census_of_the_readers()
    assert any(p.startswith(rsi.UNDECLARED_READER) and "tone_support_witness" in p for p in censo["problems"]), \
        censo["problems"]


def test_e3_una_declaracion_que_la_fuente_ya_no_pide_tambien_pone_el_censo_rojo(monkeypatch):
    """Y la segunda direccion: una fila muerta, que es lo que `TD-800` enseno a buscar."""
    import dataclasses
    inventado = dataclasses.replace(rsi.SUBJECTS_BY_ID["tone_support"], id="inventado",
                                    shadow_attribute="un_lector_que_nadie_pide")
    monkeypatch.setattr(rsi, "SUBJECTS", rsi.SUBJECTS + (inventado,))
    censo = rsi.census_of_the_readers()
    assert any(p.startswith(rsi.DECLARED_BUT_NOT_ASKED) and "un_lector_que_nadie_pide" in p
               for p in censo["problems"]), censo["problems"]


def test_e4_el_censo_es_estrecho_a_proposito_y_no_prohibe_todo_getattr():
    """La leccion del dia: una prohibicion demasiado ancha tapo dos defectos reales durante horas.

    El censo mira SOLO los `getattr` cuyo receptor se puede demostrar que es la sombra. Se mide con el control
    negativo correcto: `candidate_lab/identity.py` hace `getattr` de tres argumentos sobre el RUNNER y sobre el
    perfil --`snapshot_`, `profile`, `anchors`, `point`--, y ninguno es un lector de la sombra.
    """
    de_la_sombra = set(rsi._shadow_names("candidate_lab/session.py"))
    assert de_la_sombra, "si no viera ninguno, esta prueba no mediria nada"
    for nombre in ("snapshot_", "point", "provenance", "exception", "engine", "id"):
        assert nombre not in de_la_sombra, nombre
    assert set(rsi._shadow_names("candidate_lab/identity.py")) == set(), "identity no pide nada a la sombra"


def test_e5_la_razon_de_cada_mango_se_mide_y_no_se_cree(probe):
    """Un MANGO se dispensa con razon medida: si empezara a entregar un registro con procedencia, seria lector."""
    assert dict(rsi.HANDLES), "si no hubiera mangos, esto no mediria nada"
    assert rsi.handle_problems(probe) == []
    for nombre, razon in rsi.HANDLES:
        assert razon.strip() and getattr(probe.shadow, nombre, None) is not None, nombre


# =================================================================================================================
# F · la frontera que el mandato nombra: `MODEL_DERIVED` y `NO_PROFILE`
# =================================================================================================================
def test_f1_con_el_perfil_de_la_aplicacion_el_registro_no_lleva_ningun_valor_del_modelo(medido):
    fila = medido["reports"]["management_trace"]["rows"][rsi.C3_PROCEDENCIA]
    assert fila["verdict"] == rsi.LINKED, fila["evidence"]
    assert fila["evidence"]["is_no_profile"] is True
    assert fila["evidence"]["model_derived"] == 0, fila["evidence"]["by_provenance"]
    assert fila["evidence"]["by_provenance"], "si no contara ninguna clase, no mediria nada"


def test_f2_con_un_perfil_declarado_SI_aparecen_y_por_eso_la_frontera_distingue(probe):
    """El control positivo de la frontera: el mismo registro, con un perfil, lleva `MODEL_DERIVED`.

    Sin esto, «cero valores del modelo» podria significar que la cuenta no sabe contarlos.
    """
    import clinical_trace as ct
    import clinical_trace_example as example
    con_perfil = ct.read(example.events(), profile=example.profile())
    cuenta = {}
    for _path, item in ct._walk(con_perfil):
        cuenta[item.get("provenance")] = cuenta.get(item.get("provenance"), 0) + 1
    assert cuenta.get(ct.MODEL_DERIVED, 0) > 0, cuenta


def test_f3_un_campo_de_procedencia_cuenta_por_su_clave_y_no_por_su_valor(probe, medido):
    """Lo encontró esta guarda bajo la vista previa: `None` puede ser un significado, no una ausencia.

    `core_lineage` del registro del tono es `runtime_tone_support.availability()`: **`None`** cuando el linaje no
    tiene nada que objetar, y la razón cuando sí. Con la vista previa de certificación activa el núcleo candidato
    lee como certificado y el campo vale `None`; exigir un valor verdadero daba un eslabón roto donde no lo había.
    Lo que se exige es que la **clave** esté, y el rompedor sigue mordiendo porque la **quita**.
    """
    fila = medido["reports"]["tone_support"]["rows"][rsi.C3_PROCEDENCIA]
    assert fila["verdict"] == rsi.LINKED, fila["evidence"]
    assert fila["evidence"]["carried"]["core_lineage"] is True
    registro = probe.session.norepinephrine()
    assert "core_lineage" in registro, sorted(registro)
    import runtime_tone_support as tone
    assert registro["core_lineage"] == tone.availability(), "el registro publica el veredicto del linaje verbatim"
    # y el campo se comporta como lo que es: None o una razón, nunca otra cosa
    assert registro["core_lineage"] is None or isinstance(registro["core_lineage"], str)


# =================================================================================================================
# G · lo que esta capa NO toca
# =================================================================================================================
def test_g1_nada_de_esto_amplia_ninguna_autoridad(medido, probe):
    """La autoridad del nucleo comun sigue apagada, y el laboratorio sigue sin ser una autoridad."""
    identidad = probe.session.identity()
    assert identidad["common_core_runtime_authority"] is False
    assert identidad["runtime_authority"] == "legacy"
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    for informe in medido["reports"].values():
        for fila in informe["rows"].values():
            assert fila["verdict"] in (rsi.LINKED, rsi.BROKEN, rsi.WAIVED)


def test_g2_esta_capa_es_solo_lectura_sobre_el_arbol_y_no_hay_modelo_ni_red():
    """Ni IA, ni red, ni gasto: medido sobre el AST de los dos modulos de esta linea."""
    import ast
    prohibidos = ("requests", "httpx", "urllib.request", "anthropic", "openai", "socket")
    for archivo in ("test_real_session_integration_analysis.py", "test_real_session_integration.py"):
        arbol = ast.parse((RAIZ / archivo).read_text(encoding="utf-8"))
        nombres = set()
        for node in ast.walk(arbol):
            if isinstance(node, ast.Import):
                nombres |= {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                nombres.add(node.module)
        assert not (nombres & set(prohibidos)), (archivo, sorted(nombres & set(prohibidos)))


# =================================================================================================================
# F · la OCTAVA comprobacion: el mecanismo heredado dejo de gobernar el dominio transferido
# =================================================================================================================
def test_f1_la_octava_se_exige_al_dominio_transferido_y_la_dispensan_los_demas_con_razon_medida(medido):
    """Quien la debe y quien no, y por que. La razon de la dispensa se MIDE: el laboratorio se niega de verdad."""
    filas = {sid: informe["rows"][rsi.C8_SUSTITUCION] for sid, informe in medido["reports"].items()}
    exigidas = [sid for sid, fila in filas.items() if fila["verdict"] != rsi.WAIVED]
    assert exigidas == ["gi_pressure_domain"], exigidas
    assert filas["gi_pressure_domain"]["verdict"] == rsi.LINKED, filas["gi_pressure_domain"]
    for sid, fila in filas.items():
        if sid == "gi_pressure_domain":
            continue
        assert fila["verdict"] == rsi.WAIVED
        assert fila["evidence"]["the_lab_refuses_a_process_that_names_an_authority_flag"] is True
        assert fila["evidence"]["live_authority_domains"] == [["sbp", "dbp", "map"]]


def test_f2_las_siete_condiciones_de_la_octava_se_cumplen_en_una_sesion_real(medido):
    """El recorrido completo, condicion por condicion, con las cifras que lo sostienen."""
    fila = medido["reports"]["gi_pressure_domain"]["rows"][rsi.C8_SUSTITUCION]
    evidencia = fila["evidence"]
    assert evidencia["missing"] == [], evidencia["missing"]
    assert evidencia["turns_covered"] == evidencia["turns_in_the_walk"] >= 4
    assert evidencia["refusal_sites"] == ["family_engine.py::_surface"]
    assert evidencia["refused_writes"] >= 3 * evidencia["turns_covered"]
    assert evidencia["summary"]["authority_reassertions_off"] >= 1
    assert evidencia["summary"]["authority_reassertions_on"] == 0
    assert evidencia["summary"]["the_resident_sees_the_same"] is True
    assert evidencia["on_the_screen"]["found_with_the_layer"] is True
    assert evidencia["negative_control"]["withheld"]["present"] == []
    assert evidencia["negative_control"]["off"]["the_value_moved_from_the_arrival"] is True


def test_f3_con_la_capa_apagada_la_octava_dice_que_el_heredado_sigue_gobernando(probe, monkeypatch):
    """La direccion que muerde, y su rompedor NO hay que inventarlo: es el arbol por omision."""
    subject = rsi.SUBJECTS_BY_ID["gi_pressure_domain"]
    roto = rsi.breaker_of(rsi.C8_SUSTITUCION, subject, probe)
    modulo, nombre, valor = roto.patch
    monkeypatch.setattr(modulo, nombre, valor)
    fila = rsi.check_substitution(roto.subject, roto.probe)
    assert fila["verdict"] == rsi.BROKEN, fila
    assert roto.expected_in_the_reason in fila["how"], fila["how"]
    # Y nombra QUE falta, no un conteo: con la capa apagada no aterriza ni una sola negativa y la sobrescritura vuelve.
    assert "not_one_legacy_write_of_the_domain_lands" in fila["evidence"]["missing"]
    assert "the_overwrite_mechanism_stops_firing" in fila["evidence"]["missing"]


def test_f4_un_sujeto_que_declara_dominio_y_dispensa_la_octava_pone_la_dispensa_roja(probe, monkeypatch):
    """La otra direccion de la dispensa: declarar el dominio y dispensarla a la vez es una dispensa falsa."""
    import dataclasses
    tramposo = dataclasses.replace(rsi.SUBJECTS_BY_ID["gi_pressure_domain"],
                                   waivers=rsi.SUBJECTS_BY_ID["gi_pressure_domain"].waivers
                                   + ((rsi.C8_SUSTITUCION, "una razon cualquiera"),))
    monkeypatch.setattr(rsi, "SUBJECTS", tuple(s for s in rsi.SUBJECTS if s.id != tramposo.id) + (tramposo,))
    problemas = rsi.waiver_problems(probe)
    assert any(p.startswith(rsi.DISPENSA_FALSA) and rsi.C8_SUSTITUCION in p for p in problemas), problemas
