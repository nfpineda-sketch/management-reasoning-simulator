# Plan de retiro progresivo de las dependencias del motor heredado

Séptimo entregable del hito del mandato del 2026-12-29. **Es un plan derivado, no una medición nueva**: todas las
cifras que usa vienen de expedientes ya publicados y se citan por su fuente. No elige ninguna magnitud, no retira
nada y no concede ninguna autoridad.

## 1 · De dónde se parte, medido

| indicador del punto 1 | hoy | fuente |
|---|---:|---|
| dominios con autoridad efectiva | **1 de 9** (presión) | `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §1 |
| pacientes sostenidos íntegramente por el núcleo | **0 de 2** | ídem §3 |
| mecanismos heredados sustituidos y retirados | **0** | ídem §3 |
| lectores que consumen resultados del núcleo | **0** (`COMMON_VIEW_READERS` vacío) | ídem §3 |
| dependencias restantes del motor heredado | **14 sitios ejecutados, 12 sellados** | ídem §3 |
| techo de integración de la familia con el orden que pasa las cinco compuertas | **8 de 17 campos = 47,1 %** | ídem §3 |
| capas transitorias con criterio de retiro escrito antes de ese expediente | **1 de 10** | ídem §5 |

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 2 · La regla que ordena todo el plan

El punto 7 del mandato la fija y aquí se adopta literalmente como condición de cada paso: **no se retira una
implementación heredada antes de comprobar que el sustituto está correctamente conectado, que ningún lector
necesario sigue dependiendo de ella y que se conserva una vía de recuperación ante fallos.**

De ahí se sigue una consecuencia que conviene decir antes de cualquier calendario: **hoy no se puede retirar nada**,
porque el primer requisito —que el sustituto esté conectado— falla en los nueve dominios: cero lectores consumen el
valor común. El retiro no es el paso siguiente; es el último de cada dominio.

## 3 · El orden, y por qué es ése

El orden no lo elige este plan: lo deriva el expediente de dominios con **cinco compuertas** —que el núcleo lo
produzca, que el arribo sea exacto *tal como la pantalla lo muestra*, que el movimiento sea el mecanismo de la
enfermedad, que el residente lo vería moverse, y que **exista un sitio donde escribirlo**— y su control pasa las
cinco en los dos alcances.

1. **Presión** — ya transferida, sólo desarrollo, dos casos, tres campos.
2. **Frecuencia cardíaca** — 44 sitios, movimiento visible en 114 de 120 minutos, **tiene destino**. Antes de
   concederla hay que escribir su invariante, que hoy no existe (`TD-673`).
3. **Relleno capilar** — 51 sitios; su concesión está construida y no activable.
4. **Consciencia** — 67 sitios; su movimiento es nulo a 60 minutos en uno de los dos pacientes.

Los otros cinco dominios no entran en este orden porque **no tienen dónde aterrizar**: el único mecanismo de
escritura escribe `state["observable"]` y el laboratorio no está ahí (`TD-670`). Hemoglobina y lactato son los
**dos más baratos del censo**, de modo que un orden por coste los habría puesto primeros y se habrían estrellado.

## 4 · Los tres bloqueos estructurales, en su orden de dependencia

1. **El dominio de autoridad está escrito en el módulo** (`TD-652`): `AUTHORITY_DOMAIN` es la tripleta de la
   presión, así que ninguna concesión de otro dominio se activa por configuración por completa que esté. **Bloquea
   los pasos 2, 3 y 4 enteros.**
2. **El laboratorio no tiene destino de escritura** (`TD-670`, decisión `GI-D5`). **Bloquea cinco dominios**, y con
   ellos cuatro decisiones clínicas.
3. **El linaje activo está en `CANDIDATE`**, no certificado. Bloquea la **promoción** de cualquier dominio, no su
   desarrollo.

Los tres son técnicos y reversibles. Ninguno exige elegir una magnitud.

## 5 · Lo que cada capa transitoria debe declarar

El punto 7 exige seis campos por capa: mecanismo definitivo de destino, dependencias, criterios de aceptación,
estado de certificación, itinerario de integración y plan verificable de retiro. El inventario de las **diez** capas
con su mecanismo de destino y su criterio está en `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §5 y **no se repite aquí**.

Dos cosas que ese inventario deja dichas y que este plan recoge como trabajo pendiente:

- **Una capa no tiene destino declarado**: `gi_pilot` y `gi_pilot_ui`, porque el piloto está **pospuesto, no en
  curso**. Mientras siga pospuesto, su retiro no tiene criterio que comprobar, y eso se declara en vez de
  inventarle uno.
- **Cinco de las seis decisiones clínicas de la hemorragia digestiva están resueltas experimentalmente en arneses
  `test_*` que el tiempo de ejecución no alcanza** (`TD-674`): resueltas donde nada que el residente vea las lee.
  Retirar un mecanismo heredado apoyándose en una de ellas sería retirar contra evidencia que la aplicación no
  consume.

## 6 · Criterio de verificación del propio plan

Este plan se considera cumplido para un dominio cuando, y sólo cuando, se puede medir que: el valor común llega al
lector que la aplicación ejecuta; ningún lector necesario sigue leyendo el heredado para ese campo; existe una vía
de recuperación ante fallos probada; y el censo de dependencias restantes de ese dominio baja, medido con el mismo
atajo cuya fidelidad está comprobada contra el recorrido completo del árbol.

**Ninguna de esas cuatro condiciones se cumple hoy para ningún dominio, la presión incluida**, porque la presión
escribe pero ningún lector registrado consume su resultado como fuente.
