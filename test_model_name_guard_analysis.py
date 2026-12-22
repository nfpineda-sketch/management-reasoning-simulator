"""La guarda de privacidad, con un emparejamiento que no confunde una palabra castellana con un nombre de modelo.

`CLAUDE.md` prohíbe escribir la identidad del modelo del asistente de código en commits, comentarios y archivos del
repositorio, y varios ciclos pusieron guardas que lo comprueban. Las cinco copias comparaban por **subcadena cruda**:

    for forbidden in ("sonnet", "opus", "haiku", ...):
        assert forbidden not in text

Y «opus» está dentro de **«se propuso»**, «propusieron», «propuesta»… palabras que el propio registro de deuda usa a
cada paso. Medido el 2026-12-22: tres de las cinco guardas estaban en **rojo** por la frase «cada una se propuso con
`TD-198`», escrita por un ciclo anterior. Una guarda que grita con el texto normal del proyecto deja de leerse, y
entonces no protege nada.

El remedio **no** es acortar la lista. Es emparejar por **palabra**: el límite es «no una letra», de modo que
`Opus 5`, `opus-5`, `claude-opus` y `opus5` se encuentran, y `propuso` no. Los prefijos de identificador
(`claude-`, `gpt-`) siguen comparándose como subcadena, porque ahí el guion es parte de la forma que se busca.

Esta capa **sólo lee**: no escribe, no corre fisiología y no llama a ninguna IA.
"""
from __future__ import annotations

import re

#: Lo que se busca por PALABRA. El límite es «no una letra», no `\b`: `\b` trata el guion y el dígito como límite,
#: que es lo que queremos, pero también haría que `propuso` NO coincidiera sólo por casualidad del subrayado. Se
#: escribe explícito para que la regla sea legible.
LIMITE = r"(?<![a-zñáéíóúü])%s(?![a-zñáéíóúü])"

#: Prefijos de identificador: aquí la subcadena ES la forma buscada, porque el guion la ancla.
PREFIJOS = ("claude-", "gpt-")


def _patron(nombre: str) -> re.Pattern:
    return re.compile(LIMITE % re.escape(nombre.lower()), re.IGNORECASE)


def encontrados(texto: str, prohibidos) -> list:
    """Qué nombres prohibidos aparecen de verdad, con el fragmento donde aparecen.

    Devuelve una lista de diccionarios y no un booleano, porque una guarda que sólo dice «hay algo» obliga a buscar
    a mano: lo que hace falta al leer un fallo es QUÉ y DÓNDE.
    """
    bajo = texto.lower()
    salida = []
    for prohibido in prohibidos:
        clave = prohibido.lower()
        if clave in PREFIJOS or "-" in clave or "_" in clave or " " in clave:
            indice = bajo.find(clave)                      # forma anclada: subcadena, como antes
            if indice >= 0:
                salida.append({"prohibido": prohibido, "modo": "subcadena",
                               "fragmento": texto[max(0, indice - 30):indice + len(clave) + 30]})
            continue
        encaje = _patron(clave).search(texto)              # nombre suelto: palabra entera
        if encaje:
            salida.append({"prohibido": prohibido, "modo": "palabra",
                           "fragmento": texto[max(0, encaje.start() - 30):encaje.end() + 30]})
    return salida
