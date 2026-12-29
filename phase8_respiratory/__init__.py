"""Fase 8: los pacientes respiratorios completos, como candidatos reversibles y medidos.

*[2026-12-29, punto 4 del mandato: «El objetivo es representar pacientes respiratorios completos, no simplemente
modificar su frecuencia respiratoria o saturación.» — `TD-605`, `TD-606`, `FD-RESP-05`.]*

Este paquete es de **SÓLO DESARROLLO**. Lee `clinical_core` a propósito —de eso se trata el estudio— y está
declarado como tal en `test_shadow_core_isolation.DEVELOPMENT_ONLY_PACKAGES`, igual que `phase5_families` y
`phase6_mechanisms`. La exención no se regala: lo que la hace segura es que **ningún módulo que no sea de prueba
lo importa**, y eso lo **mide** la guarda, no lo promete este docstring.

Nada aquí está aprobado, elegido ni validado. Todos los candidatos son reversibles: se aplican con
`dataclasses.replace` sobre copias de los anclajes y del perfil, **no editan `clinical_core/`**, no abren ninguna
enmienda del linaje, no alteran el candidato en certificación, no declaran ningún testigo elegido y ninguna
pantalla los importa. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
"""

VERSION = "PHASE8-RESPIRATORY-1"
