"""La enumeración vigente del Management Trace: **ocho** piezas y **siete** dimensiones, adoptadas por decisión.

POR QUÉ EXISTE. `TD-2900` quedó abierta el 2027-01-01 con este criterio de retiro, literal: «que la lista de los
doce entre en el repositorio con su fuente, **o que una decisión docente declare que las ocho declaradas son la
enumeración vigente**». El mandato de continuidad nocturna cumple la segunda rama, también literal:

> «Adopta las ocho piezas y siete dimensiones que el repositorio declara actualmente. No inventes doce componentes
> para satisfacer una cifra de un mandato anterior.»

QUÉ FIJA. Que la enumeración **es** la que el árbol ya declara, leída de sus propias fuentes y no copiada aquí, y
que nadie la amplíe o la recorte en silencio. El valor de esta prueba no es el número: es que el número tenga que
declararse. Un mandato anterior enumeró doce cosas observables, esa lista nunca entró al repositorio, y tres
mediciones distintas se hicieron sobre ocho mientras un informe decía doce. Adoptar cierra esa discrepancia sin
inventar cuatro nombres para que la cifra cuadre.

QUÉ NO HACE. No aprueba las piezas clínicamente ni educativamente, no las cablea a ninguna pantalla nueva y no
cambia lo que el residente ve. Adoptar una enumeración es decidir **cómo se cuenta**, no validar lo contado.
"""
from __future__ import annotations

import test_management_trace_eight_pieces_analysis as piezas_mod
import test_reasoning_evidence as dimensiones_mod

#: La decisión que cierra `TD-2900`, con su cita. Se declara aquí para que la prueba la lea en vez de que la
#: enumeración quede fijada por costumbre.
ADOPTED_BY = ("mandato de continuidad nocturna del 2027-01-01, resolución de TD-2900: «Adopta las ocho piezas y "
              "siete dimensiones que el repositorio declara actualmente. No inventes doce componentes para "
              "satisfacer una cifra de un mandato anterior.»")

#: Lo que la adopción fija: cuántas hay de cada clase. Las **identidades** no se copian: se leen de sus fuentes.
ADOPTED_COUNTS = {"pieces": 8, "dimensions": 7}


def test_a1_las_dos_enumeraciones_son_las_que_el_arbol_declara():
    """Leídas de su fuente, no copiadas: si alguien añade o quita una, esta prueba cae y hay que decir por qué."""
    assert len(piezas_mod.EIGHT_PIECES) == ADOPTED_COUNTS["pieces"], piezas_mod.EIGHT_PIECES
    assert len(dimensiones_mod.DIMENSIONS) == ADOPTED_COUNTS["dimensions"], dimensiones_mod.DIMENSIONS


def test_a2_ninguna_esta_repetida_ni_vacia():
    nombres = [p[0] for p in piezas_mod.EIGHT_PIECES]
    assert len(set(nombres)) == len(nombres), nombres
    assert all(str(n).strip() for n in nombres), nombres
    ids = [d["id"] for d in dimensiones_mod.DIMENSIONS]
    assert len(set(ids)) == len(ids), ids
    assert all(str(i).strip() for i in ids), ids


def test_a3_cada_dimension_declara_que_lee_y_en_que_momento():
    """Una dimensión sin campos que leer sería un rótulo. El momento importa porque tres de las siete se leen
    **después** de que el reloj avanzó o en una decisión posterior, y confundirlos fue un defecto real."""
    momentos = set()
    for d in dimensiones_mod.DIMENSIONS:
        assert d.get("reads"), d["id"]
        assert d.get("moment"), d["id"]
        momentos.add(d["moment"])
    assert len(momentos) >= 2, momentos


def test_b1_la_adopcion_cita_la_decision_que_la_concede():
    """Sin la cita, la enumeración sería una costumbre. El punto 4 del mandato prohíbe registrar una aprobación que
    no existe, así que la cita es la única forma de que la adopción sea comprobable."""
    assert "TD-2900" in ADOPTED_BY and "2027-01-01" in ADOPTED_BY
    assert "No inventes doce" in ADOPTED_BY


def test_b2_no_existe_en_el_arbol_ninguna_lista_de_doce_observables():
    """El control de la prohibición: que nadie haya «completado» la cifra inventando cuatro nombres.

    Se mide sobre los módulos que declaran enumeraciones del Trace, no sobre el árbol entero: lo que se prohíbe es
    una lista de doce **piezas o dimensiones**, no que el número doce aparezca en cualquier sitio.
    """
    # *[2027-01-02: la primera versión de esta regla miraba CUALQUIER constante de doce entradas y cazó
    # `_COUNT_KEYS`, que son doce claves de conteo y no una enumeración de observables. Era demasiado ancha: lo que
    # se prohíbe es que aparezca una lista de doce **piezas o dimensiones**, no que doce sea un número prohibido.
    # Ahora mira sólo constantes públicas cuyo nombre declare que enumeran esas cosas, que es donde la lista
    # inventada tendría que vivir para que alguien la contara.]*
    for modulo in (piezas_mod, dimensiones_mod):
        for nombre in dir(modulo):
            if nombre.startswith("_") or not nombre.isupper():
                continue
            if not any(palabra in nombre for palabra in ("PIECE", "DIMENSION", "OBSERVABLE", "COMPONENT")):
                continue
            valor = getattr(modulo, nombre)
            if isinstance(valor, (list, tuple)) and len(valor) == 12:
                raise AssertionError(f"{modulo.__name__}.{nombre} enumera doce: si es la lista de los doce "
                                     f"observables, necesita su fuente; si no, no debería parecerlo")


def test_b3_adoptar_no_es_validar():
    """Lo que esta capa NO concede, dicho en la prueba y no sólo en la prosa del encabezado."""
    doc = __doc__ or ""
    for frase in ("no las cablea a ninguna pantalla nueva", "cambia lo que el residente ve",
                  "Adoptar una enumeración es decidir"):
        assert frase in doc, frase
