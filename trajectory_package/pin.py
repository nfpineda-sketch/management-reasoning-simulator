"""P10-TP · El digesto del registro del paquete, fijado EN CÓDIGO y **fuera** del código que lo genera.

POR QUÉ UN MÓDULO PROPIO. El registro lleva en su procedencia la huella del código que lo produjo (`census.py`, `groups.py`,
`index.py` y las declaraciones del constructor). Si el digesto se fijara dentro de uno de esos archivos, fijarlo cambiaría la
huella y la huella cambiaría el digesto: una espiral. Vive aquí, en un archivo que **no** entra en la huella, igual que los
cargadores del entorno docente fijan el suyo fuera del constructor de su conjunto.

Un digesto que el archivo afirma de sí mismo no fija nada; éste es el que fija. Regenerar el paquete es un acto deliberado
que cambia esta línea.
"""
from __future__ import annotations

#: *[2027-01-01, `TD-2556`]* Repinchado al sellarse la V3, que es la representación que guarda el estado del
#: candidato en el linaje después de la certificación técnica de la octava enmienda. El valor anterior, el de la
#: V2: 1b4b56f396da1dba2c807c43c77c64c0fef7d3ca3cd72211ff94ac75f5251755.
RECORD_DIGEST = "59373520b6e6e339696f05924c60349ee93d0f12031e36ea3aeef92ec3d89900"
