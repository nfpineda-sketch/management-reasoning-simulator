"""Fija el mapa de los dominios que el mandato nombra para GI.

Lo que protege: que las tres clases no vuelvan a confundirse, que ningún dominio se declare vivo sin tener lo que
le falta, y que «registrado» nunca se lea como «activado» ni como «clínicamente correcto».
"""
from __future__ import annotations

import test_gi_domain_registry_analysis as g


def test_a1_el_mapa_no_tiene_problemas():
    assert g.problems() == [], g.problems()


def test_a2_la_lista_del_mandato_son_dos_requisitos_y_nueve_dominios():
    """Once cosas enumeró el mandato, y dos de ellas no son dominios sino condiciones de todos."""
    assert len(g.CROSS_CUTTING) == 2 and len(g.THE_NINE_DOMAINS) == 9
    palabras = {p for _, p in g.CROSS_CUTTING}
    assert "lectores reales del núcleo" in palabras
    assert "sustitución de escritores heredados" in palabras


def test_b1_cada_dominio_cita_las_palabras_del_mandato():
    for nombre, fila in g.domain_status().items():
        assert fila["mandate_words"].strip(), nombre


def test_b2_las_tres_clases_estan_pobladas_y_son_disjuntas():
    clases = g.by_class()
    assert len(clases) == 3
    todos = [d for grupo in clases.values() for d in grupo]
    assert len(todos) == len(set(todos)) == 9
    for nombre, grupo in clases.items():
        assert grupo, f"la clase {nombre} quedó vacía"


def test_b3_cada_clase_declara_que_le_falta_y_no_es_lo_mismo():
    """El punto del mapa: si las tres clases pidieran lo mismo, no harían falta tres."""
    textos = set(g.WHAT_EACH_CLASS_NEEDS.values())
    assert len(textos) == 3
    for clase, texto in g.WHAT_EACH_CLASS_NEEDS.items():
        assert len(texto) > 80, clase


def test_c1_el_laboratorio_pide_una_ruta_que_no_existe():
    """Medido y no supuesto: esos cinco campos la sala los nombra y nunca viajan en el estado, y por eso
    `gi_laboratory` saca 2 de 6 en las pruebas causales."""
    filas = g.domain_status()
    for nombre in ("gi_haemoglobin", "gi_lactate", "gi_acid_base"):
        assert "A_WRITE_ROUTE_FOR_A_FIELD_THE_STATE_DOES_NOT_CARRY" in filas[nombre]["missing"], nombre
    campos = {c for nombre in ("gi_haemoglobin", "gi_lactate", "gi_acid_base") for c in filas[nombre]["fields"]}
    assert campos == {"hemoglobin_g_dl", "lactate_mmol_l", "ph", "pco2_mm_hg", "bicarbonate_mmol_l"}


def test_c2_el_estado_interno_no_tiene_observable_que_gobernar():
    filas = g.domain_status()
    for nombre in ("gi_intravascular_balance", "gi_source_control"):
        assert filas[nombre]["fields"] == (), nombre
        assert "A_WAY_TO_DEMONSTRATE_SUBSTITUTION_WITHOUT_AN_OBSERVABLE" in filas[nombre]["missing"], nombre


def test_c3_los_observables_de_sala_nombran_campos_que_el_observable_vivo_tiene():
    """Nada de nombres inventados: los campos son los que el encuentro real lleva."""
    vivos = {"crt", "dbp", "discomfort", "extremities", "glucose_mg_dl", "hr", "map", "mental_status",
             "pain_score", "peripheral_perfusion", "pulse_present", "respiratory_rate", "respiratory_support",
             "rhythm", "sbp", "spo2", "temperature_c", "visual", "work_of_breathing"}
    filas = g.domain_status()
    for nombre in g.by_class()[g.ROOM_OBSERVABLE]:
        for campo in filas[nombre]["fields"] + filas[nombre]["derived"]:
            assert campo in vivos, f"{nombre}: {campo} no está en el observable vivo"


def test_d1_el_registro_se_lee_del_arbol_y_no_se_declara():
    """Si esta prueba se rompiera porque se registró un dominio nuevo, eso es correcto: lo que no puede es
    quedarse escrito a mano mientras el árbol dice otra cosa."""
    registro = g.registered_today()
    assert set(registro) == {"pressure", "perfusion"}
    assert registro["pressure"]["live"] is True
    assert registro["perfusion"]["live"] is False


def test_d2_ningun_dominio_puede_estar_vivo_con_faltantes():
    for nombre, fila in g.domain_status().items():
        if fila["live"]:
            assert not fila["missing"], f"{nombre} se declara vivo y le faltan cosas: {fila['missing']}"


def test_e1_el_mas_cercano_se_deriva_de_lo_que_le_falta():
    cerca = g.the_closest_one()
    filas = g.domain_status()
    minimo = min(len(f["missing"]) for f in filas.values())
    assert len(filas[cerca["domain"]]["missing"]) == minimo
    assert cerca["how_many_missing"] == minimo


def test_e2_estar_cerca_en_arquitectura_no_es_estar_listo_en_clinica():
    """La salvedad que impide leer este mapa como una luz verde: el relleno del núcleo EMPEORA tras la
    reanimación, y ésa es la decisión D5, que sigue abierta."""
    salvedad = g.the_closest_one()["caveat"]
    assert "D5" in salvedad and ("EMPEORA" in salvedad or "empeora" in salvedad)


def test_f1_el_mapa_no_concede_nada():
    import json
    texto = json.dumps({"s": g.domain_status(), "c": g.the_closest_one()}, default=str).lower()
    for prohibida in ("validado clínicamente", "aprobado para residentes", "revisión docente completada",
                      "clinically validated", "approved for residents"):
        assert prohibida not in texto, prohibida
    junto = " ".join(g.WHAT_THIS_DOES_NOT_ESTABLISH).lower()
    assert "revisión docente" in junto and "no existe" in junto
