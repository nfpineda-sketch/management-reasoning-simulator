"""`TD-501` · El anclaje vuelve al taller como **lectura sellada**, sin deshacer el corte de `TD-493`.

Lo que estas pruebas protegen, en orden:

- que el registro se **recalcule** y dé exactamente lo mismo, de modo que si la regla certificada del arribo
  cambiara, esto se pusiera rojo en vez de que la pantalla siguiera diciendo lo de antes;
- que el lector del lado de la aplicación **no alcance el núcleo**: ni `clinical_core` ni `phase5_families`, ni
  directamente ni por ningún camino de importación;
- que la pantalla diga **de dónde** sale el veredicto, y que una lectura sellada nunca se presente como viva;
- que el registro cubra **todo** el banco, y que falte un caso se diga en vez de inventarse un veredicto.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

import case_workshop_anchoring as sellado
import historical_records as hr

ROOT = Path(__file__).resolve().parent


def _arnes():
    pytest.importorskip("phase5_families.workshop_anchoring")
    import phase5_families.workshop_anchoring as wa
    return wa


# --- A · el registro se recalcula ------------------------------------------------------------------------------

def test_a1_el_registro_publicado_es_el_que_el_arnes_vuelve_a_calcular():
    """ADAPTADA el 2026-12-31 (`TD-897`), aplicando el contrato que la propia API escribe.

    `historical_records.same_generating_code` lo dice literalmente: «ONLY then may a regeneration be compared with it:
    under other code the stored record is evidence of what the OTHER code produced, and **a difference is not a defect
    of either**». Comparar sin comprobarlo era saltarse ese contrato, y por eso esta prueba se puso roja cuando
    `1e74fed4` (`TD-597`, 2026-12-29) tocó `phase5_families/arrival.py`, que es una de las dos piezas que este
    registro declara como código generador.

    MEDIDO: el CONTENIDO del registro --lo que de verdad afirma-- se reproduce **exacto**; lo único que difiere es la
    huella de ese código y, por tanto, el sello. El registro no se reescribe (es inmutable) y la comparación no se
    afloja: cuando el código es el mismo se exige igualdad total, y cuando ha cambiado se exige igualdad de todo el
    contenido y se dice qué pieza se movió. Escribir el **sucesor** es lo que el contrato pide a continuación y queda
    como decisión pendiente, porque el registro está indexado.
    """
    wa = _arnes()
    publicado = json.loads(wa.RECORD_PATH.read_text(encoding="utf-8"))
    vivo = wa.reproduce()
    if hr.same_generating_code(publicado, wa.generating_code()):
        assert vivo == publicado
        return
    sin_sello = lambda record: {k: v for k, v in record.items() if k not in ("provenance", "record_digest")}
    assert sin_sello(vivo) == sin_sello(publicado), "el contenido tiene que reproducirse aunque el código se mueva"
    movidas = sorted(name for name, digest in wa.generating_code().items()
                     if publicado["provenance"]["generating_code"].get(name) != digest)
    assert movidas == ["phase5_families/arrival.py"], movidas
    assert publicado["provenance"]["generating_code_fingerprint"] != vivo["provenance"][
        "generating_code_fingerprint"], "si la huella no se moviera, no habría nada que declarar"


def test_a2_el_registro_esta_sellado_y_su_procedencia_no_tiene_problemas():
    publicado = json.loads(_arnes().RECORD_PATH.read_text(encoding="utf-8"))
    assert hr.record_problems(publicado) == []
    assert hr.provenance_problems(publicado["provenance"]) == []


def test_a3_el_sello_se_rompe_si_el_contenido_cambia():
    """Control positivo: un sello que no protege no es un sello."""
    publicado = dict(json.loads(_arnes().RECORD_PATH.read_text(encoding="utf-8")))
    publicado["families"] = dict(publicado["families"])
    publicado["families"]["gi_bleed"] = {"gi_bleed_57m": {"anchors": False, "why_it_would_not_anchor": ["x"]}}
    assert hr.record_problems(publicado) != []


# --- B · el lector de la aplicación no alcanza el núcleo --------------------------------------------------------

def test_b1_el_lector_no_nombra_el_nucleo_ni_el_paquete_de_desarrollo():
    fuente = (ROOT / "case_workshop_anchoring.py").read_text(encoding="utf-8")
    assert "clinical_core" not in fuente
    assert "phase5_families" not in fuente


def test_b2_importarlo_no_trae_el_nucleo_a_la_memoria():
    """Medido, no declarado: se importa en un intérprete limpio y se mira qué módulos quedaron cargados."""
    import subprocess
    salida = subprocess.run(
        [sys.executable, "-c",
         "import sys, case_workshop_anchoring as a; a.counts();"
         "print([n for n in sys.modules if n.split('.')[0] in ('clinical_core','phase5_families')])"],
        cwd=str(ROOT), capture_output=True, text=True, timeout=300)
    assert salida.returncode == 0, salida.stderr[-800:]
    assert salida.stdout.strip().endswith("[]"), salida.stdout


# --- C · lo que entrega, y lo que no inventa -------------------------------------------------------------------

def test_c1_cubre_todas_las_variantes_del_banco():
    import clinical_cases
    publicado = json.loads(_arnes().RECORD_PATH.read_text(encoding="utf-8"))
    for family, found in clinical_cases.FAMILIES.items():
        for variant in (found or {}).get("variants") or ():
            veredicto = sellado.verdict_of(family, str(variant["id"]))
            assert veredicto["anchors"] in (True, False), (family, variant["id"], veredicto)
    assert publicado["counts"]["variants"] == sum(
        len((found or {}).get("variants") or ()) for found in clinical_cases.FAMILIES.values())


def test_c2_un_caso_que_el_registro_no_tiene_no_recibe_un_veredicto_inventado():
    veredicto = sellado.verdict_of("gi_bleed", "no_existe_este_caso")
    assert veredicto["anchors"] is None
    assert veredicto["why_it_would_not_anchor"] == ["the sealed record does not cover this case"]


def test_c3_cada_veredicto_viene_con_su_fecha_y_su_registro():
    veredicto = sellado.verdict_of("gi_bleed", "gi_bleed_57m")
    assert veredicto["read_on"] == "2026-12-27"
    assert veredicto["record_id"] == "CASE_WORKSHOP_ANCHORING_V1"


def test_c4_los_dos_que_no_se_anclan_son_los_medidos_y_dicen_por_que():
    publicado = json.loads(_arnes().RECORD_PATH.read_text(encoding="utf-8"))
    sin_anclar = sorted(case_id for cases in publicado["families"].values()
                        for case_id, item in cases.items() if not item["anchors"])
    assert sin_anclar == ["anaphylaxis_63m_betablocked", "bradycardia_avb3_78f"]
    for case_id in sin_anclar:
        family = next(f for f, cases in publicado["families"].items() if case_id in cases)
        assert "sinus" in " ".join(sellado.verdict_of(family, case_id)["why_it_would_not_anchor"])


# --- D · el taller y la procedencia ----------------------------------------------------------------------------

def test_d1_sin_lector_vivo_el_taller_lee_el_registro_sellado():
    import case_workshop as cw
    cw.use_physiology(None)
    plantillas = cw.templates_of("bradycardia")
    assert {t["source"] for t in plantillas} == {"SEALED_RECORD"}
    assert all(t["read_on"] == "2026-12-27" for t in plantillas)
    sin_anclar = [t for t in plantillas if not t["anchors"]]
    assert [t["case_id"] for t in sin_anclar] == ["bradycardia_avb3_78f"]


def test_d2_con_lector_vivo_el_taller_lo_dice_y_coincide_con_lo_sellado():
    """Que la lectura sellada y la viva digan lo mismo es el punto: una es la otra, fechada."""
    wa = _arnes()
    import phase5_families.workshop_reader as wr
    import case_workshop as cw
    try:
        cw.use_physiology(wr.reader())
        vivo = {t["case_id"]: (t["anchors"], t["source"]) for t in cw.templates_of("bradycardia")}
    finally:
        cw.use_physiology(None)
    sellados = {t["case_id"]: t["anchors"] for t in cw.templates_of("bradycardia")}
    assert {k: v[1] for k, v in vivo.items()} == {k: "LIVE_READER" for k in vivo}
    assert {k: v[0] for k, v in vivo.items()} == sellados
    assert wa.RECORD_ID  # el registro que las empareja existe y tiene nombre


def test_d3_la_lectura_sellada_nunca_se_presenta_como_viva():
    import case_workshop_screen as screen
    import case_workshop as cw
    cw.use_physiology(None)
    for plantilla in cw.templates_of("bradycardia"):
        pie = screen._pie_del_anclaje(plantilla)
        assert "sealed record" in pie and "not a live one" in pie, pie
        assert "2026-12-27" in pie, pie
