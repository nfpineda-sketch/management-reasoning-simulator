"""P10-TP · El digesto del registro del paquete, fijado EN CÓDIGO y **fuera** del código que lo genera.

POR QUÉ UN MÓDULO PROPIO. El registro lleva en su procedencia la huella del código que lo produjo (`census.py`, `groups.py`,
`index.py` y las declaraciones del constructor). Si el digesto se fijara dentro de uno de esos archivos, fijarlo cambiaría la
huella y la huella cambiaría el digesto: una espiral. Vive aquí, en un archivo que **no** entra en la huella, igual que los
cargadores del entorno docente fijan el suyo fuera del constructor de su conjunto.

Un digesto que el archivo afirma de sí mismo no fija nada; éste es el que fija. Regenerar el paquete es un acto deliberado
que cambia esta línea.
"""
from __future__ import annotations

RECORD_DIGEST = "1b4b56f396da1dba2c807c43c77c64c0fef7d3ca3cd72211ff94ac75f5251755"
