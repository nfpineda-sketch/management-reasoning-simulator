"""Las DOS puertas que separan una orden de norepinefrina de un observable que se mueva, medidas y en serie.

SÓLO LECTURA. No declara ningún testigo, no elige ninguna magnitud, no toca `clinical_core/` ni ningún adaptador
registrado, y ninguna pantalla lo importa.

Existe porque el recorrido real del laboratorio dejó un hallazgo --«la norepinefrina no mueve nada de lo que se
mira»-- y la causa parecía una sola: que el adaptador de la hemorragia digestiva no mapea el fármaco. Medido, son
dos, y están **en serie**, de modo que el orden de trabajo no es opcional:

1. **La certificación del núcleo activo.** `runtime_tone_support` rehúsa construir el perfil mientras el núcleo
   activo no sea un miembro **certificado** del linaje (`ToneSupportUnavailable`). Mientras esa puerta esté cerrada
   el mapeo del tono no se puede ni **probar**, ni siquiera sobre la copia de desarrollo no registrada que el propio
   módulo ofrece para eso. La vista previa de certificación **no** la abre: `core_lineage_verdict()` sigue negando
   `active_core_certified` con ella activa, y así debe ser, porque la vista previa es para las pruebas marcadas y no
   para el veredicto real.
2. **La declaración del testigo en el adaptador.** `tone_support_witness` es `None` en **todos** los adaptadores
   registrados, así que aunque la primera puerta se abriera, la sombra seguiría sin mapear el fármaco.

La consecuencia práctica, que es lo que esta medición aporta: **cuánto movería la presión un vasopresor no se puede
medir hoy**, de modo que la decisión de cablear la vía común de tono no está «pendiente de decisión docente» sino
**bloqueada aguas arriba**. Certificar es lo que permite medirla; decidirla sigue siendo clínico y viene después.
"""

import pytest

import runtime_shadow_evidence as rse
import runtime_shadow_families as fam
import runtime_tone_support as tone


def gates() -> dict:
    """Las dos puertas, leídas: la del linaje y la de la declaración. No se abre ninguna."""
    verdict = rse.core_lineage_verdict()
    certified = bool(verdict.get("certified"))
    declared = {family: adapter.tone_support_witness for family, adapter in sorted(fam.ADAPTERS.items())}
    return {"lineage": {"active_core": verdict.get("active_core"), "status": verdict.get("status"),
                        "certified": certified, "failed": list(verdict.get("failed") or ())},
            "declaration": declared,
            "declared_by": [family for family, witness in declared.items() if witness is not None]}


def test_b1_la_primera_puerta_es_la_certificacion_y_el_mapeo_la_respeta():
    """Si el núcleo activo no está certificado, el mapeo del tono REHÚSA, y con un motivo que lo nombra."""
    # La condicion se lee del propio modulo del tono y no del veredicto, porque son dos lecturas distintas: bajo la
    # vista previa de certificacion `availability()` ya deja pasar mientras `certified` sigue en False. Lo que esta
    # prueba protege es la IMPLICACION --mapeo indisponible, luego rehusa-- y para eso hay que preguntarselo a quien
    # decide, que es `availability()`.
    porque = tone.availability()
    if porque is None:
        pytest.skip("el mapeo del tono ya esta disponible en esta corrida: esta puerta no es la que bloquea")
    assert "certified" in porque or "lineage" in porque or "core" in porque, porque
    with pytest.raises(tone.ToneSupportUnavailable) as refuso:
        tone.with_tone_support(fam.ADAPTERS["gi_bleed"], "CENTER_REFERENCE").profile("committed_default")
    assert "certified" in str(refuso.value), str(refuso.value)


def test_b2_bajo_la_vista_previa_solo_el_campo_certified_sigue_diciendo_la_verdad():
    """Medido, y es la trampa de lectura de todo este asunto.

    Con la vista previa activa y el nucleo CANDIDATE, el mismo veredicto devuelve `status` CERTIFIED y `failed`
    vacio --el simulacro que las pruebas marcadas deben ver-- mientras `certified` sigue en False. No es un defecto:
    es el campo honesto resistiendo al simulacro. Pero significa que una guarda escrita contra `failed` o contra
    `status` lee el simulacro y no el estado, y por eso aqui se lee SIEMPRE `certified`.
    """
    verdict = rse.core_lineage_verdict()
    if verdict.get("status") == "CERTIFIED" and not verdict.get("certified"):
        assert list(verdict.get("failed") or ()) == [], verdict
    if not verdict.get("certified") and verdict.get("status") == "CANDIDATE":
        assert "active_core_certified" in list(verdict.get("failed") or ()), verdict


def test_b3_la_segunda_puerta_es_la_declaracion_y_hoy_no_la_pasa_nadie():
    """Medido sobre los adaptadores REGISTRADOS, que son los que la sombra del laboratorio lee."""
    g = gates()
    assert set(g["declaration"]) == set(fam.ADAPTERS), sorted(set(g["declaration"]) ^ set(fam.ADAPTERS))
    assert g["declared_by"] == [], g["declared_by"]


def test_b4_las_dos_puertas_estan_EN_SERIE_y_abrir_una_no_basta():
    """Lo que hace que el orden de trabajo no sea opcional: ninguna de las dos sola deja pasar al fármaco."""
    g = gates()
    pasa = g["lineage"]["certified"] and bool(g["declared_by"])
    assert not pasa, g
    # Y la razón de que no pase está nombrada, no supuesta: al menos una de las dos está cerrada.
    assert (not g["lineage"]["certified"]) or (not g["declared_by"]), g


def test_b5_declarar_el_testigo_no_es_elegir_una_magnitud_nueva():
    """El testigo que habría que declarar tiene sus cuatro valores YA fijados: declararlo no inventa ningún número."""
    valores = tone.witness_values("CENTER_REFERENCE")
    assert set(valores) and all(isinstance(v, (int, float)) for v in valores.values()), valores
    # Un testigo que no existe se rehúsa POR NOMBRE: la lista no se amplía desde aquí.
    with pytest.raises(Exception):
        tone.witness_values("UN_TESTIGO_QUE_NO_EXISTE")


def test_b6_este_arnes_no_declara_ni_concede_nada():
    """La guarda de su propio alcance, sobre el árbol de sintaxis: ninguna escritura y ninguna constante de concesión."""
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            nombre = nodo.func.attr if isinstance(nodo.func, ast.Attribute) else getattr(nodo.func, "id", "")
            assert nombre not in {"write_text", "write_bytes", "mkdir", "dump", "dumps"}, nombre
        if isinstance(nodo, ast.Assign):
            for destino in nodo.targets:
                nombre = getattr(destino, "id", "") or ""
                assert not nombre.isupper() or len(nombre) <= 2, nombre


def test_b7_cuando_la_primera_puerta_abre_se_puede_MEDIR_cuanto_moveria_el_vasopresor():
    """Lo que la decision clinica necesita y hoy no se puede obtener: el tamanio del efecto, caso por caso.

    No declara el testigo en ningun adaptador registrado: usa la copia de desarrollo que el propio modulo ofrece. Una
    corrida bajo la vista previa de certificacion NO es evidencia de que el linaje real acepte el nucleo, y por eso lo
    que esta prueba afirma es la FORMA del efecto --sube la presion, con retardo, y no instantaneamente-- y nunca que
    una magnitud este aprobada.
    """
    try:
        copia = tone.with_tone_support(fam.ADAPTERS["gi_bleed"], "CENTER_REFERENCE")
        perfil = copia.profile("committed_default")
    except tone.ToneSupportUnavailable:
        pytest.skip("la primera puerta sigue cerrada: el mapeo del tono no se puede probar")
    from clinical_core import integration
    valores = tone.witness_values("CENTER_REFERENCE")
    escritor = tone.NorepinephrineRateHistory(
        id="o1", start_minute=20, rate_mcg_min=8.0, changes=(), orders=(("o1", 20, 8.0, tone.STARTED),),
        half_effect_rate_mcg_min=valores["half_effect_rate_mcg_min"],
        onset_tau_min=valores["onset_tau_min"], offset_tau_min=valores["offset_tau_min"])
    for case_id in fam.ADAPTERS["gi_bleed"].cases:
        anclas = copia.anchors(case_id, "committed_default")
        sin = integration.run(anclas, (), 60, perfil).derived()
        con = integration.run(anclas, (escritor,), 60, perfil).derived()
        lee = lambda fila: (fila.to_dict() if hasattr(fila, "to_dict") else dict(fila))
        # En el minuto de la orden no ha cambiado nada: una orden en el minuto s actúa sobre (s, s+1].
        assert lee(sin[20])["sbp"] == lee(con[20])["sbp"], (case_id, "la orden movio su propio minuto")
        # Despues si, y hacia arriba: eso es lo que hace un vasoconstrictor.
        assert lee(con[60])["sbp"] > lee(sin[60])["sbp"], (case_id, lee(con[60])["sbp"], lee(sin[60])["sbp"])
        # Y no es un salto: el efecto a los cinco minutos es menor que el efecto a los cuarenta.
        pronto = lee(con[25])["sbp"] - lee(sin[25])["sbp"]
        tarde = lee(con[60])["sbp"] - lee(sin[60])["sbp"]
        assert 0 < pronto < tarde, (case_id, pronto, tarde)
        # El arnes es de medicion: informa las cifras que la decision clinica necesita (visibles con `-s`), sin
        # afirmar que ninguna este aprobada.
        print(f"    {case_id}: sin NE sbp {lee(sin[60])['sbp']:.1f} -> con 8 mcg/min sbp {lee(con[60])['sbp']:.1f} "
              f"(+{tarde:.1f} mmHg a los 40 min de la orden; +{pronto:.1f} a los 5)")
