"""FD-P10-02/05: el adaptador de autoridad del dominio de perfusión y la lectura medida de lo que falta.

POR QUÉ ESTÁ AQUÍ Y NO EN `perfusion_view/`. Medido, no supuesto: la aplicación importa `perfusion_view`, y la guarda
de aislamiento (`test_shadow_core_isolation::_reachable`) trata **un paquete como un solo nodo** cuyas aristas son la
unión de las de todos sus archivos. Poner aquí dentro un módulo que importa `runtime_authority` o `family_engine`
haría que la aplicación alcanzara el núcleo **por el paquete**, fuera de los dos cruces declarados — exactamente el
defecto que `TD-446` midió para el paquete curricular y que se cerró **cortando el camino**, no relajando la guarda.

Así que el adaptador vive en un paquete que **ninguna** raíz importa. Las aristas van de aquí **hacia**
`perfusion_view`, nunca al revés, y por eso `perfusion_view` conserva sus aristas de antes, byte por byte.

Este `__init__.py` **no importa nada** a propósito: quien necesita el adaptador pide `perfusion_authority.adapter`, y
quien necesita la lectura pide `perfusion_authority.requirements`.
"""
PACKAGE_VERSION = "P10-02"
#: Por qué este paquete existe aparte, para que no se "arregle" fusionándolo con `perfusion_view` más adelante.
WHY_A_SEPARATE_PACKAGE = (
    "la aplicación importa `perfusion_view`, y la guarda de aislamiento mide un paquete como un solo nodo: un "
    "módulo que importara `runtime_authority` desde dentro de `perfusion_view` haría que la aplicación alcanzara el "
    "núcleo fuera de los dos cruces declarados (`TD-446`, mismo defecto, misma reparación: cortar el camino)")
