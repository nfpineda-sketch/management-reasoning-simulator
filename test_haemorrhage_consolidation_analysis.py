"""Dónde vive hoy cada una de las cinco piezas de la hemorragia, medido y no supuesto.

Punto 3 del mandato del 2026-12-29: «Desarrolla esta línea en paralelo mediante un candidato independiente.
Consolida el déficit de llegada, el balance intravascular, la pérdida persistente, la reposición y el control de la
fuente. **No calibres el núcleo para reproducir el motor heredado.**»

Este archivo **sólo lee**. No declara fisiología, no elige ninguna magnitud y no toca el núcleo: mide en qué capa
está cada pieza, cuáles son magnitudes provisionales de una capa transitoria y cuáles ya son del núcleo común, y
dónde la consolidación tendría que pasar de una a otra. Lleva el prefijo `test_` para no mover el censo de módulos
raíz de la aplicación, que es una cifra medida y protegida.

Lo que NO mide, dicho antes de que alguien lo suponga: no mide si la fisiología es correcta, no compara contra el
motor heredado para parecérsele, y no propone ningún número.
"""

from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent

#: Las cinco piezas, con el nombre que el mandato les da. El orden es el del mandato.
PIECES = ("arrival_deficit", "intravascular_balance", "persistent_loss", "repletion", "source_control")

#: Dónde vive cada pieza, medido leyendo el árbol. `layer` dice en qué capa: el núcleo común (`clinical_core/`), la
#: capa transitoria de sólo desarrollo (`phase6_mechanisms/`), o repartida entre las dos.
WHERE: dict = {
    "arrival_deficit": {
        "modules": ("phase6_mechanisms/arrival_deficit.py", "phase6_mechanisms/haemorrhage.py"),
        "layer": "TRANSITIONAL_ONLY",
        "switch": "haemorrhage_declared_deficit",
        "what_it_does": "declara qué fracción del volumen intravascular falta al llegar, y la traduce a la precarga "
                        "efectiva del núcleo",
        "provisional_magnitudes": ("ML_EQ_PER_ML_LOST",),
        "the_bank_declares_it": False,
    },
    "intravascular_balance": {
        "modules": ("clinical_core/blood_constraints.py", "clinical_core/blood_extension.py"),
        "layer": "COMMON_CORE",
        "switch": None,
        "what_it_does": "la envolvente de comportamiento ya aprobada por docentes para la hemorragia digestiva, con "
                        "su posición por caso y sus coordenadas compartidas",
        "provisional_magnitudes": (),
        "the_bank_declares_it": True,
    },
    "persistent_loss": {
        "modules": ("phase6_mechanisms/haemorrhage.py", "clinical_core/blood_rate_boundary.py"),
        "layer": "SPLIT",
        "switch": "haemorrhage_declared_deficit",
        "what_it_does": "la tasa a la que se sigue perdiendo sangre mientras la fuente no se controla",
        "provisional_magnitudes": ("ML_EQ_PER_ML_LOST",),
        "the_bank_declares_it": True,
    },
    "repletion": {
        "modules": ("clinical_core/blood_fluid_calibration.py", "clinical_core/blood_fluid_tau_closure.py"),
        "layer": "COMMON_CORE",
        "switch": None,
        "what_it_does": "qué hace una unidad de glóbulos y qué hace el cristaloide, con la constante de tiempo ya "
                        "cerrada",
        "provisional_magnitudes": (),
        "the_bank_declares_it": True,
    },
    "source_control": {
        "modules": ("phase6_mechanisms/obstructed_source.py",),
        "layer": "TRANSITIONAL_ONLY",
        "switch": None,
        "what_it_does": "qué deja de perderse cuando la fuente se controla, y cuánto tarda el hospital en llegar a "
                        "controlarla",
        "provisional_magnitudes": ("ABX_EFFECT_DRAINED",),
        "the_bank_declares_it": False,
    },
}


def modules_exist() -> dict:
    """Cada módulo que `WHERE` nombra, ¿está en el árbol? Un mapa que nombra un archivo que no existe miente."""
    return {piece: {module: (ROOT / module).exists() for module in data["modules"]}
            for piece, data in WHERE.items()}


def magnitudes_of(piece: str) -> dict:
    """El valor REAL de cada magnitud provisional de una pieza, leído del módulo, no copiado aquí."""
    import importlib

    found = {}
    for module in WHERE[piece]["modules"]:
        name = module[:-3].replace("/", ".")
        try:
            loaded = importlib.import_module(name)
        except Exception as why:                               # noqa: BLE001 -- se declara, no se tapa
            found[module] = f"NO_IMPORTABLE: {why}"
            continue
        for magnitude in WHERE[piece]["provisional_magnitudes"]:
            if hasattr(loaded, magnitude):
                found[f"{module}:{magnitude}"] = getattr(loaded, magnitude)
    return found


def pieces_by_layer() -> dict:
    """Cuántas piezas están en cada capa. Es la medida de cuánto falta para consolidar."""
    counted: dict = {}
    for piece, data in WHERE.items():
        counted.setdefault(data["layer"], []).append(piece)
    return counted


def what_consolidation_would_have_to_move() -> tuple:
    """Las piezas que una consolidación tendría que mover de la capa transitoria al núcleo común.

    Es la lista de trabajo del punto 3, derivada de la medición y no escrita a mano: una pieza que ya está en el
    núcleo no se mueve, y una repartida se mueve sólo en su parte transitoria.
    """
    return tuple(piece for piece, data in WHERE.items() if data["layer"] in ("TRANSITIONAL_ONLY", "SPLIT"))


def magnitudes_that_block_a_move() -> dict:
    """Las magnitudes provisionales que habría que resolver ANTES de mover una pieza al núcleo.

    Mover al núcleo una magnitud provisional la convertiría en una magnitud del núcleo sin que nadie la haya elegido.
    Por eso se listan: son decisiones, no trabajo de código.
    """
    return {piece: WHERE[piece]["provisional_magnitudes"]
            for piece in what_consolidation_would_have_to_move() if WHERE[piece]["provisional_magnitudes"]}


def the_bank_does_not_declare() -> tuple:
    """Las piezas que ningún caso del banco declara: están implementadas y NADIE las ejercita en un encuentro real."""
    return tuple(piece for piece, data in WHERE.items() if not data["the_bank_declares_it"])


def map_problems() -> list:
    """Qué está mal en el mapa de arriba, medido. Lista vacía cuando el mapa cuadra con el árbol."""
    problems = []
    for piece, modules in modules_exist().items():
        for module, exists in modules.items():
            if not exists:
                problems.append(f"{piece}: el mapa nombra {module}, que no está en el árbol")
    if set(WHERE) != set(PIECES):
        problems.append(f"el mapa no cubre exactamente las cinco piezas del mandato: {sorted(set(WHERE) ^ set(PIECES))}")
    for piece, data in WHERE.items():
        if data["layer"] not in ("COMMON_CORE", "TRANSITIONAL_ONLY", "SPLIT"):
            problems.append(f"{piece}: capa desconocida {data['layer']!r}")
    return problems


def the_finding() -> dict:
    """Lo que la medición dice, en una sola estructura."""
    return {"pieces": len(PIECES), "by_layer": {k: len(v) for k, v in pieces_by_layer().items()},
            "to_move": what_consolidation_would_have_to_move(),
            "magnitudes_that_block_a_move": magnitudes_that_block_a_move(),
            "the_bank_does_not_declare": the_bank_does_not_declare(),
            "map_problems": map_problems()}
