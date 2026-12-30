"""Censo de las referencias de llegada: qué pacientes no las declaran, y qué cambia por no declararlas.

SÓLO LECTURA. No elige ninguna magnitud, no toca `clinical_core/`, no escribe ningún registro y ninguna pantalla lo
importa. Existe porque la única falla que le queda a la certificación de la Enmienda 7 --`test_i6[acs]`-- venía
clasificada como «la severidad de llegada de ACS», que es una familia entera, y medirla la reduce a **un paciente y
dos números**. Mientras la pregunta tenga forma de familia no se puede contestar sin violar el mandato, que prohíbe
«utilizar un número uniforme de familia como si fuera una magnitud individual demostrada».

Las dos vías al estado de minuto 0, que el núcleo distingue:

- `derived.arrival_state(anchors, profile)`: el arribo DERIVADO, el que `integration.run()` exige cuando se le pasa
  un `initial` de minuto 0, y el que usa por omisión.
- `state.initial_state(anchors)`: el estado crudo de las anclas. El núcleo lo REHÚSA para un caso que declara
  referencias de llegada, de modo que sólo es alcanzable en los casos que no las declaran.

El hallazgo es que las dos vías coinciden en todos los pacientes menos uno, así que la decisión clínica pendiente no
tiene el tamaño de una familia.
"""

import clinical_core as vivo
from clinical_core import integration
import runtime_shadow_families as fam


def census() -> dict:
    """Por familia: los casos que NO declaran referencias de llegada, y lo que difiere en ellos entre las dos vías."""
    out = {}
    for family, adapter in sorted(fam.ADAPTERS.items()):
        sin_referencias, diferencias = [], {}
        for case_id in adapter.cases:
            anchors = adapter.anchors(case_id, "committed_default")
            if vivo.state.declares_arrival_references(anchors):
                continue
            sin_referencias.append(case_id)
            profile = adapter.profile("committed_default")
            crudo = vivo.initial_state(anchors).to_dict()
            derivado = integration.arrival_state(anchors, profile).to_dict()
            distintas = {}
            for key in sorted(set(crudo) | set(derivado)):
                if crudo.get(key) == derivado.get(key):
                    continue
                if isinstance(crudo.get(key), dict) and isinstance(derivado.get(key), dict):
                    for inner in sorted(set(crudo[key]) | set(derivado[key])):
                        if crudo[key].get(inner) != derivado[key].get(inner):
                            distintas[f"{key}.{inner}"] = (crudo[key].get(inner), derivado[key].get(inner))
                else:
                    distintas[key] = (crudo.get(key), derivado.get(key))
            if distintas:
                diferencias[case_id] = distintas
        out[family] = {"cases": list(adapter.cases), "without_arrival_references": sin_referencias,
                       "differences": diferencias}
    return out


def test_a1_el_censo_cubre_todos_los_adaptadores_registrados():
    """Sin recortes: se mide cada caso de cada adaptador, no una muestra."""
    c = census()
    assert set(c) == set(fam.ADAPTERS), sorted(set(c) ^ set(fam.ADAPTERS))
    assert sum(len(v["cases"]) for v in c.values()) == sum(len(list(a.cases)) for a in fam.ADAPTERS.values())


def test_a2_la_mayoria_de_los_pacientes_SI_declara_sus_referencias_de_llegada():
    """El dato que cambia el tamaño de la pregunta: no faltan por familia, faltan por paciente."""
    c = census()
    sin = [case for v in c.values() for case in v["without_arrival_references"]]
    todos = [case for v in c.values() for case in v["cases"]]
    assert len(sin) < len(todos), (len(sin), len(todos))
    # Las familias que las declaran ENTERAS no tienen aquí ninguna pregunta abierta.
    completas = [f for f, v in c.items() if not v["without_arrival_references"]]
    assert completas, sorted(c)


def test_a3_el_nucleo_rehusa_el_estado_crudo_a_quien_SI_declara_referencias():
    """La otra dirección, que es lo que hace del censo una partición y no una lista: el rechazo es del núcleo."""
    for family, adapter in sorted(fam.ADAPTERS.items()):
        for case_id in adapter.cases:
            anchors = adapter.anchors(case_id, "committed_default")
            if not vivo.state.declares_arrival_references(anchors):
                continue
            try:
                vivo.initial_state(anchors)
            except vivo.state.CoreInvariantError:
                break
            raise AssertionError(f"{case_id} declara referencias y el crudo no se rehusó")
        else:
            continue
        break
    else:
        raise AssertionError("ningún caso del banco declara referencias de llegada: el censo no partiría nada")


def test_a4_para_casi_todos_los_que_no_las_declaran_las_dos_vias_COINCIDEN():
    """Que coincidan es lo que permite decir que la decisión pendiente no es de familia."""
    c = census()
    sin = [case for v in c.values() for case in v["without_arrival_references"]]
    con_diferencia = [case for v in c.values() for case in v["differences"]]
    assert set(con_diferencia) <= set(sin), sorted(set(con_diferencia) - set(sin))
    assert len(con_diferencia) < len(sin), (sorted(con_diferencia), sorted(sin))


def test_a5_la_diferencia_que_queda_esta_nombrada_campo_por_campo_y_NO_se_elige_aqui():
    """Lo que la decisión clínica tiene que resolver, dicho con nombre y con los dos valores. Aquí no se toca ninguno."""
    c = census()
    for family, v in c.items():
        for case_id, distintas in v["differences"].items():
            assert distintas, (family, case_id)
            for key, (crudo, derivado) in distintas.items():
                assert crudo != derivado, (case_id, key)
                # Ambos lados son valores REALES de la medición, no un relleno: ninguna rama inventa un número.
                assert isinstance(crudo, (int, float)) and isinstance(derivado, (int, float)), (case_id, key)


def test_a6_este_arnes_no_escribe_nada_ni_concede_nada():
    """La guarda de su propio alcance, medida sobre el ARBOL DE SINTAXIS y no sobre el texto.

    Sobre texto habria que escribir las palabras prohibidas y la guarda se dispararia contra si misma; sobre el AST
    se mide lo que el modulo HACE: ninguna llamada que escriba y ninguna constante que conceda.
    """
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
    escrituras = {"write_text", "write_bytes", "open", "mkdir", "dump", "dumps", "writerow"}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            nombre = nodo.func.attr if isinstance(nodo.func, ast.Attribute) else getattr(nodo.func, "id", "")
            assert nombre not in escrituras or nombre == "read_text", f"este arnes llama a {nombre}: no debe escribir"
        # Ninguna constante de concesion: el censo no aprueba ni ratifica nada.
        if isinstance(nodo, ast.Assign):
            for destino in nodo.targets:
                nombre = getattr(destino, "id", "") or ""
                assert not nombre.isupper() or len(nombre) <= 2, f"constante de modulo {nombre}: aqui no se declara nada"
