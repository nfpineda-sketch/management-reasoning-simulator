"""La puerta de entrada de un currículo oficial verificado: qué deja pasar y, sobre todo, qué no.

Lo que protege: que la verificación de un documento oficial sea un trabajo de DATOS que una persona entrega, y que
este repositorio no pueda darse por verificado a sí mismo. Un marcador de posición se rechaza por su texto.

Lo que no protege: pasar la puerta no aprueba ninguna competencia como criterio de evaluación ni hace al simulador
capaz de observarla. Eso sigue siendo una decisión docente que no se toma aquí.
"""
from __future__ import annotations

import datetime
import json

import pytest

import curricular_intake as ci
import curricular_program as cp
import curricular_registry as cr

AYER = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()


def _documento(**cambios) -> dict:
    base = {"organization": "ACGME", "document": "Internal Medicine Milestones 2.0",
            "version": "segunda revisión, noviembre de 2020", "url": "https://www.acgme.org/…/milestones.pdf",
            "verified_on": AYER, "verified_by": "la persona docente del programa",
            "specialty": "internal_hospital_medicine", "page_convention": "numeración impresa del PDF, 1-based"}
    return {**base, **cambios}


def _declaracion(**cambios) -> dict:
    base = {"program_id": "INTERNAL_HOSPITAL_MEDICINE", "document": _documento(),
            "competencies": [{"code": "PC-2", "label": "Manages patients with progressive responsibility",
                              "locator": "p. 7",
                              "behaviors": [{"behavior": "States the working model before acting",
                                             "locator": "p. 7, nivel 3"}]}]}
    return {**base, **cambios}


def _carpeta(tmp_path, monkeypatch, archivos: dict):
    carpeta = tmp_path / "intake"
    carpeta.mkdir()
    for nombre, contenido in archivos.items():
        (carpeta / nombre).write_text(json.dumps(contenido) if not isinstance(contenido, str) else contenido,
                                      encoding="utf-8")
    monkeypatch.setenv(ci.INTAKE_DIR_ENV, str(carpeta))
    return carpeta


# -- A. la puerta ----------------------------------------------------------------------------------------------
def test_a1_una_declaracion_verificada_completa_pasa_y_puede_leer_evidencia():
    programa = ci.declare(_declaracion())
    assert programa["document_state"] == ci.VERIFIED
    assert cr.may_read_evidence(programa) is True
    assert programa["role"] == "intake"
    assert programa["competencies"][0]["code"] == "PC-2"


@pytest.mark.parametrize("campo", ci.VERIFICATION_FIELDS)
@pytest.mark.parametrize("marcador", ["(a completar)", "nobody", "not verified", "TBD", "pendiente", "", "   ",
                                      "(to be supplied)", "n/a"])
def test_a2_un_marcador_de_posicion_en_la_verificacion_se_rechaza_por_su_texto(campo, marcador):
    """Los tres campos que sólo una persona puede llenar. Cualquier forma de «todavía no» cierra la puerta."""
    with pytest.raises(ci.IntakeError) as error:
        ci.check(_declaracion(document=_documento(**{campo: marcador})))
    assert campo in str(error.value) or "needs" in str(error.value)


def test_a3_una_fecha_de_verificacion_en_el_futuro_se_rechaza():
    manana = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    with pytest.raises(ci.IntakeError, match="future"):
        ci.check(_declaracion(document=_documento(verified_on=manana)))


def test_a4_una_fecha_que_no_es_iso_se_rechaza():
    with pytest.raises(ci.IntakeError, match="ISO date"):
        ci.check(_declaracion(document=_documento(verified_on="noviembre de 2020")))


def test_a5_los_ocho_campos_del_documento_se_exigen_y_se_nombran():
    documento = _documento()
    documento.pop("url")
    with pytest.raises(ci.IntakeError, match="url"):
        ci.check(_declaracion(document=documento))


def test_a6_una_entrada_que_se_declara_provisional_se_acepta_con_marcadores_y_no_lee_evidencia():
    """La regla que ya regía: un documento que nadie verificó no es una fuente, pero puede declararse igual
    mientras diga lo que es."""
    programa = ci.declare(_declaracion(document_state=ci.PROVISIONAL,
                                       document=_documento(verified_by="nadie", verified_on="no verificado",
                                                           page_convention="(a completar)")))
    assert programa["document_state"] == ci.PROVISIONAL
    assert cr.may_read_evidence(programa) is False


def test_a7_una_competencia_sin_comportamiento_observable_se_rechaza():
    with pytest.raises((ci.IntakeError, cp.ProgramError)):
        ci.declare(_declaracion(competencies=[{"code": "PC-2", "label": "…", "locator": "p. 7", "behaviors": []}]))


def test_a8_una_entrada_sin_programa_o_sin_competencias_se_rechaza():
    with pytest.raises(ci.IntakeError):
        ci.check(_declaracion(program_id="   "))
    with pytest.raises(ci.IntakeError):
        ci.check(_declaracion(competencies=[]))
    with pytest.raises(ci.IntakeError, match="document_state"):
        ci.check(_declaracion(document_state="CASI_VERIFICADO"))


# -- B. el directorio ------------------------------------------------------------------------------------------
def test_b1_un_directorio_ausente_no_es_un_error(tmp_path, monkeypatch):
    monkeypatch.setenv(ci.INTAKE_DIR_ENV, str(tmp_path / "no-existe"))
    found = ci.declared()
    assert found["exists"] is False and found["programs"] == {} and found["refused"] == {}
    # Y el registro sigue dando sus dos programas declarados en código.
    # 2026-12-28: `IN_CODE` nombra los identificadores que el modulo declara --el combinado superado incluido, para
    # que una entrada no pueda resucitarlo-- y `programs()` sirve los vigentes. Sin directorio, lo que sirve es
    # exactamente lo declarado MENOS lo superado, que es lo que esta prueba quiere decir.
    assert sorted(cr.programs()) == sorted(set(cr.IN_CODE) - set(cr.superseded_programs()))


def test_b2_un_archivo_rechazado_va_con_su_motivo_y_los_demas_siguen_cargando(tmp_path, monkeypatch):
    _carpeta(tmp_path, monkeypatch, {
        "bueno.json": _declaracion(program_id="NEPHROLOGY"),
        "malo.json": _declaracion(program_id="CARDIOLOGY", document=_documento(verified_by="(a completar)")),
        "roto.json": "{no es json",
    })
    found = ci.declared()
    assert sorted(found["programs"]) == ["NEPHROLOGY"]
    assert sorted(found["refused"]) == ["malo.json", "roto.json"]
    assert "placeholder" in found["refused"]["malo.json"]


def test_b3_dos_archivos_para_el_mismo_programa_el_segundo_se_rechaza(tmp_path, monkeypatch):
    _carpeta(tmp_path, monkeypatch, {"a.json": _declaracion(program_id="NEPHROLOGY"),
                                     "b.json": _declaracion(program_id="NEPHROLOGY")})
    found = ci.declared()
    assert sorted(found["programs"]) == ["NEPHROLOGY"]
    assert "one file a programme" in found["refused"]["b.json"]


def test_b4_una_entrada_no_reemplaza_un_programa_declarado_en_codigo(tmp_path, monkeypatch):
    _carpeta(tmp_path, monkeypatch, {"suplantar.json": _declaracion(program_id=cr.EMERGENCY_MEDICINE)})
    # El registro sigue dando el de Urgencia declarado en código, verificado contra sus tres documentos.
    urgencia = cr.programs()[cr.EMERGENCY_MEDICINE]
    assert urgencia["role"] == "reference" and urgencia["documents"]
    # Y lo dice: la entrada se leyó, pasó la puerta, y aun así se ignora.
    assert cr.intake()["ignored"] == {cr.EMERGENCY_MEDICINE: ("declared in code by this module: an intake does "
                                                              "not replace it")}


def test_b5_una_especialidad_nueva_entra_al_registro_por_su_archivo(tmp_path, monkeypatch):
    _carpeta(tmp_path, monkeypatch, {"nefro.json": _declaracion(program_id="NEPHROLOGY")})
    found = cr.programs()
    assert "NEPHROLOGY" in found
    assert found["NEPHROLOGY"]["document_state"] == ci.VERIFIED
    # Y la medición de adaptabilidad la cuenta sin cambiar de módulo.
    assert "NEPHROLOGY" in cr.adaptability()["programs"]


# -- C. lo que nunca hace --------------------------------------------------------------------------------------
def test_c1_leer_una_entrada_no_escribe_nada(tmp_path, monkeypatch):
    carpeta = _carpeta(tmp_path, monkeypatch, {"nefro.json": _declaracion(program_id="NEPHROLOGY")})
    antes = {p.name: p.read_bytes() for p in sorted(carpeta.iterdir())}
    ci.declared(); ci.declared()
    assert {p.name: p.read_bytes() for p in sorted(carpeta.iterdir())} == antes


def test_c2_pasar_la_puerta_no_aprueba_nada():
    programa = ci.declare(_declaracion())
    assert cr.approval_of(programa) == cr.NOT_APPROVED
    assert cr.may_be_read_formatively(programa) is False
    assert cr.may_assess_competence(programa) is False
    assert "does not approve" in programa["intake"]["what_it_is_not"]


def test_c3_el_modulo_no_escribe_y_no_ejecuta_la_entrada():
    import pathlib
    fuente = pathlib.Path(ci.__file__).read_text()
    assert "write_text" not in fuente and "exec(" not in fuente and "eval(" not in fuente
    assert "import_module" not in fuente
