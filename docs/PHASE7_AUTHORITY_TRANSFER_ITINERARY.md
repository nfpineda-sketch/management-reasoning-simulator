# El itinerario de transferencia de autoridad

**Decisión que lo autoriza:** punto 1 del mandato del 2026-12-29, la prioridad principal — «Construye un itinerario
concreto para que los mecanismos que ya funcionan sobre el núcleo puedan convertirse progresivamente en fuentes
autorizadas de los observables de la aplicación … **No impongas como requisito previo resolver toda la fisiología
del paciente para avanzar con un dominio que ya tenga condiciones suficientes de aceptación.**»

## 1. La brecha, celda por celda

Seis familias certificadas × nueve observables del dominio = **54 celdas**.

| estado | celdas |
|---|---:|
| la aplicación ya lee el núcleo | **3** |
| lista para transferir, pendiendo sólo de una decisión | **0** |
| el núcleo todavía no lo produce | **31** |
| **el núcleo lo produce y nada lo lee** | **20** |

Las 3 transferidas son `gi_bleed` en `sbp`, `dbp` y `map`. **Las 20 de la cuarta fila son la brecha**, y cada una
tiene nombre, bloqueo y requisitos.

## 2. El hallazgo: la prioridad principal está bloqueada por la certificación

**Ninguna celda está a un solo paso**, y las veinte lo están por la misma condición: `phase2_digest`, que se niega
con el motivo `active_core_certified` porque el núcleo activo (`PHASE2_AMENDMENT_7`) es **`CANDIDATE`**.

Es la **misma** causa que clasifica las 57 fallas del candidato anterior. De modo que el punto 1 y el punto 7 son
un solo problema: **mientras el linaje activo no se certifique, no hay transferencia posible**, por mucha
fisiología que se migre.

### Precisión que importa
La **clave** de la condición es `phase2_digest`; `active_core_certified` es el **texto de su motivo**. Las diez
claves que `runtime_authority.gate` devuelve son `authority_flag`, `approved_snapshot`, `family_and_case`,
`environment`, `authority_domain`, `no_pilot`, `no_unsupported_action`, `layer_version`,
`explicit_development_grant` y `phase2_digest`. Confundir el motivo con la clave impediría verificar la condición
por su nombre, así que queda corregido también en la clasificación de las 57.

## 3. El siguiente dominio, elegido midiendo

| observable | familias que lo producen | familias donde la app lo lee |
|---|---:|---:|
| **`pulse_rate_bpm`** | **4** | 0 |
| `crt_s` | 3 | 0 |
| `sbp` · `dbp` · `map` | 3 | 1 |
| `consciousness_level` · `respiratory_rate` · `spo2` | 2 | 0 |
| `lactate` | 1 | 0 |

**`pulse_rate_bpm` es el candidato**: lo producen cuatro familias y la aplicación no lo lee en ninguna, así que es
el que menos fisiología nueva necesita. Transferirlo **no exige resolver el resto del paciente**, que es
exactamente lo que el mandato pide no imponer.

Queda la tensión conocida con `TD-594`: la FC de llegada observada no se reproduce desde la intrínseca, y eso hay
que resolverlo antes de que la FC del núcleo pueda ser la que se muestre.

## 4. Las seis columnas, por celda

1. **qué calcula el núcleo** — medido corriendo los escritores de la familia con y sin ellos;
2. **qué lee la aplicación** — la concesión viva (`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11`), cruzada con los
   casos de cada adaptador;
3. **qué sigue produciendo el heredado** — todo lo que la aplicación no lee del núcleo;
4. **qué impide transferir** — las condiciones de la compuerta que esa celda no cumple, por su nombre;
5. **qué necesita la transferencia** — certificación del linaje, una concesión versionada que nombre familia, caso
   y observable, una instantánea aprobada para desarrollo y una revisión docente de trayectorias;
6. **cómo se retira el heredado** — **no por familia, sino por observable**: cuando la aplicación lo lee del núcleo
   en **todas** las familias que lo producen y ninguna pantalla conserva la ruta heredada.

## 5. Lo que este itinerario NO hace

- no transfiere ninguna autoridad: sólo lee el estado actual;
- no abre ninguna concesión ni toca ninguna bandera (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`);
- no elige ningún parámetro ni aprueba ninguna instantánea;
- no dice que un observable esté clínicamente bien, sólo que el núcleo lo produce;
- no reemplaza la revisión docente de trayectorias que cada transferencia necesita.
