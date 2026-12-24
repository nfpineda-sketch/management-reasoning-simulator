# Política de verificación y certificación escalonada

Estado: **vigente y permanente** desde el 2026-12-19 (encargo docente del 2026-12-19). Reemplaza la regla de
hecho anterior —«ante la duda, suite completa»— sin retirar el ejecutor anterior ni ninguna prueba.

Esta política dice **cuánta verificación exige cada cambio** y **qué no puede relajarse nunca**. No concede
ninguna autorización: commit, push, promoción de enmienda y despliegue siguen rigiéndose por `CLAUDE.md` y por
el Decision File.

---

## 1. La auditoría que la motiva (medida, no estimada)

Todas las cifras se midieron el 2026-12-19 sobre este repositorio, en el contenedor de desarrollo (4 núcleos,
16 GB, Python 3.11.18).

### 1.1 Lo que cuesta arrancar

| Medición | Valor |
|---|---|
| `import app` | **3,20 s** (de los cuales `streamlit` 1,59 s) |
| `import clinical_core` | 0,22 s |
| arranque de `pytest` sin pruebas | 0,56 s |
| recolección del manifiesto completo (`--collect-only`, 598 archivos) | **73 s** |
| memoria | no es cuello de botella: picos en MB sobre 16 GB |

### 1.2 Lo que hay que ejecutar

| Medición | Valor |
|---|---|
| archivos `test_*.py` | **598** (562 con pruebas; 36 son herramientas sin pruebas propias) |
| pruebas declaradas | **15 094** |
| correlación tamaño del archivo ↔ número de pruebas | **0,375** |

### 1.3 Las dos clases de costo, que difieren 200 veces

Muestra estratificada, cada archivo cronometrado solo:

| Archivo | Pruebas | Segundos | ms por prueba |
|---|---:|---:|---:|
| `test_phase0_acceptance_battery.py` | 604 | 163,5 | 271 |
| `test_phase3_order_safety_hardening.py` | 355 | 70,3 | 198 |
| `test_phase3_gi_stage3b_page.py` | 11 | 38,0 | **3 452** |
| `test_phase3_arrival_joint_solve.py` | 12 | 34,7 | 2 891 |
| `test_build_identity.py` | 5 | 13,9 | 2 785 |
| `test_corrections_registry.py` | 316 | 5,0 | 16 |
| `test_clinical_core_primitives.py` | 26 | 1,1 | 43 |
| `test_curricular_registry.py` | 7 | 0,8 | 115 |

Y hay archivos enteros que cuestan lo que un subconjunto completo. Medidos en la certificación integral:
`test_clinical_core_closure_guard.py` **1 515 s**, `test_clinical_core_acs_migration.py` 1 267 s,
`test_clinical_core_collapse_audit.py` 1 177 s, `test_clinical_core_acid_base.py` 1 126 s,
`test_clinical_core_collapse_architecture.py` 1 113 s. Son los guardias del núcleo común, y están **todos** en
la lista fija del nivel 2: por eso el nivel 2 en un ejecutor estándar pasa de la hora, y su tiempo de espera en
integración continua está en 120 minutos. No se recorta la lista: lo que protege sigue protegido.

Hay pruebas de **16 ms** y pruebas de **3 452 ms**. Las caras son las que levantan la página real (`AppTest`) o
recalculan digestos del núcleo; las baratas leen estructuras ya construidas. Ni el tamaño del archivo ni el
número de pruebas predicen el costo.

### 1.4 El fallo que el ejecutor anterior no veía

Cuatro corridas consecutivas de la suite completa terminaron **sin resultado utilizable**:

1. invalidada porque se editaron dos documentos mientras corría;
2. cancelada a petición;
3. agotó el tiempo de espera de **una hora por partición** (código 124) y contó **cero** pruebas pese a haber
   ejecutado miles: el XML queda a medio escribir y el resumen suma lo que el XML dice;
4. murió sin dejar resumen cuando desapareció su proceso padre, dejando dos huérfanos que `pkill -f` no alcanzó
   porque el patrón sólo nombraba al padre.

El defecto de fondo no es el tiempo: es que **una partición que expira aporta cero y el total queda
silenciosamente menor, con `valida: true`**. Sin un manifiesto contra el cual conciliar, una corrida verde no
demuestra que se ejecutó lo que había que ejecutar.

---

## 2. Los tres niveles

| | Qué corre | Cuándo es obligatorio | Costo medido |
|---|---|---|---|
| **Nivel 1** · focalizado | los archivos de prueba de lo que se tocó | en cada cambio, antes de seguir | segundos a minutos |
| **Nivel 2** · fisiológico y de contrato | fisiología del núcleo, invariantes, linaje, concesiones, aislamiento, registros, guardias del lector y las trayectorias afectadas | antes de cerrar un cambio de comportamiento compartido | minutos |
| **Nivel 3** · certificación integral | las 15 094 pruebas sobre un candidato inmutable | **antes de promover una enmienda del núcleo**, de re-ligar una concesión y de cerrar una etapa | decenas de minutos |

Reglas de uso:

- **el nivel 3 sigue siendo obligatorio antes de promover una enmienda.** No se ejecuta después de cada
  modificación intermedia: para eso están los niveles 1 y 2;
- un nivel no sustituye al anterior: el 3 no exime de haber corrido el 1 sobre lo tocado;
- **una suite anterior más pruebas parciales no es una certificación**, y se informa así;
- el nivel 2 tiene una lista fija (`NIVEL2_FIJO` en el ejecutor) más las pruebas de lo tocado. La lista fija es,
  literalmente: `test_clinical_core_*.py`, `test_phase2_amendment_*.py`, `test_phase3_*lineage*.py`,
  `test_shadow_core_isolation.py`, `test_phase3_pressure_grant.py`, `test_phase3_ne_authority.py`,
  `test_phase3_historical_record_versioning.py`, `test_gi_reader_guards.py`, `test_mechanism_matrix.py` y
  `test_runtime_shadow_plumbing.py`.

  *Corregido el 2026-12-21.* Este párrafo describía la lista por patrones aproximados —`*_isolation*`, `*grant*`,
  `*records*`, `*reader*`— que **no** son los del ejecutor, y nombraba `run_regressions.py`, que **nada** corría:
  ni el ejecutor ni el flujo lo mencionaban. Las regresiones son ahora un paso propio del trabajo de nivel 2 en
  GitHub Actions (54 s, 56/56 activas medidas ese día), y la lista queda transcrita en vez de parafraseada. Las
  dos últimas entradas son compuertas ejecutables que existían y no guardaban nada porque ningún nivel las
  corría.

### Cómo se invoca

```bash
V=.claude/skills/verificar-y-entregar/scripts/verificacion.py
python3 $V nivel1 test_eso_que_toque.py                 # focalizado
python3 $V nivel2                                        # lista fija; añade archivos si quieres
python3 $V nivel3 --salida <dir nuevo fuera del repo>    # certificación integral
```

El ejecutor anterior, `suite_particionada.py`, **no se retira**: queda como referencia histórica y como
segunda implementación independiente para contrastar un resultado.

---

## 3. Lo que el ejecutor garantiza (y cómo está probado)

`verificacion.py`, con sus quince pruebas en `test_verificacion_executor.py`, que comprueban lo que **no** debe
dejar pasar:

| Garantía | Cómo se consigue | Prueba |
|---|---|---|
| ninguna certificación verde con pruebas faltantes, duplicadas o no ejecutadas | manifiesto por `--collect-only` y conciliación de identificadores contra el JUnit XML, no de totales | `test_a1`, `test_a3` |
| las pruebas parametrizadas se cuentan una por una | el identificador se reconstruye del XML (`xunit2` no escribe el atributo `file`) | `test_a2` |
| un candidato que cambia durante la corrida la invalida | huella del árbol al inicio y al final | `test_b1`, `test_b2` |
| reanudar sólo lo que pertenece a la misma corrida | cabecera con candidato, manifiesto, entorno y configuración; si una difiere, **no se reanuda** y se dice cuál | `test_c1`, `test_c2`, `test_c3` |
| no quedan procesos huérfanos ni hace falta matar por patrón | un grupo de procesos por archivo (`start_new_session`), muerto con `SIGTERM` y luego `SIGKILL` por `killpg` | `test_d1` |
| nunca se registran secretos | del entorno se guardan los **nombres** de las variables `MRS_*`, jamás sus valores | `test_d2` |
| el reparto usa el tiempo medido, no el tamaño | LPT sobre `tiempos.json`, que guarda el máximo medido por archivo | `test_d3` |

Además, sin prueba propia pero medido en uso: progreso incremental con `fsync` por archivo (una corrida que
muere deja todo lo ejecutado, no cero), cola compartida en vez de particiones fijas (una estimación equivocada
se corrige sola) y tiempo de espera **por archivo**, no por partición.

---

## 4. Garantías no negociables

Rigen sobre cualquier optimización futura. Ninguna de estas se cambia por velocidad:

1. **no se elimina ninguna prueba fisiológica** ni se reduce su cobertura para ir más rápido;
2. **no se flexibilizan las tolerancias clínicas** ni los umbrales de las invariantes;
3. **no se reutilizan resultados de candidatos distintos**: la cabecera lo impide y, si alguna vez no lo
   impidiera, el resultado se descarta;
4. **los registros históricos y los linajes certificados se preservan**: un registro generado es inmutable y una
   representación nueva es un registro **sucesor** (FD-RECORD-01 a 04);
5. **las compuertas de autoridad siguen cerradas para núcleos no certificados**: las cuatro condiciones de la
   compuerta de linaje no se tocan, y una prueba marcada `real_core_lineage` nunca acepta la vista previa;
6. **la vista previa de certificación vive sólo en el entorno de pruebas**: `MRS_CORE_CERTIFICATION_PREVIEW` con
   su plugin explícito, nunca en la aplicación;
7. **certificación técnica ≠ validación clínica docente.** El nivel 3 verde dice que el software hace lo que sus
   pruebas declaran. No dice que la fisiología sea correcta, ni que una trayectoria sea clínicamente aceptable,
   ni que algo pueda usarse con residentes. Eso lo decide una persona docente, por los flujos de revisión, y
   queda en su propio registro;
8. **las pruebas no llaman a proveedores de IA ni leen datos reales de residentes.** La verificación corre con el
   banco de imágenes apagado, sin red y sin credenciales.

---

## 5. Integración continua

`.github/workflows/verificacion.yml`. Lo primero, porque es lo que `TD-490` costó aprender:

> **Un trabajo que ejecuta pruebas del núcleo certifica, y certificar exige el entorno de referencia.** `nivel2`,
> `nivel3` y `focalizada` piden `ubuntu-24.04` **por su nombre** --nunca `ubuntu-latest`, que cambia de imagen bajo
> los pies-- y CPython `3.11.18` exacto, y los tres comprueban la huella numérica y **fallan cerrado** antes de
> correr una sola prueba. `plan` y `consolidar` no corren pruebas, así que no lo necesitan. El **único** trabajo que
> usa `ubuntu-latest` a propósito es `equivalencia`, porque su oficio es medir en qué se diferencia otra plataforma
> de la referencia y en la referencia no tendría nada que medir. La serie `Q` de `test_verificacion_executor.py` lee
> el flujo y fija esta distinción.

Los trabajos:

- **nivel 2** en cada `push` a las ramas de desarrollo: la lista fija, en paralelo, sobre el commit empujado;
- **equivalencia multiplataforma**, junto al nivel 2 y **nunca** una compuerta: `continue-on-error`, veredicto
  ternario y ninguna tolerancia concedida. Hasta `TD-490` era un paso *dentro* del nivel 2, y eso ataba el nivel 2
  a `ubuntu-latest`;
- **nivel 3** sólo por `workflow_dispatch`, con el SHA del candidato como entrada obligatoria: matriz de
  trabajos paralelos sobre el **mismo** candidato inmutable, artefactos con los XML, los logs y los tiempos, e
  informe consolidado que falla si el manifiesto no concilia.

El nivel 3 no se dispara solo, a propósito: consume minutos y debe correr sobre un candidato que alguien
declaró estable.

**Estado de ejecución, al 2026-12-24:** este párrafo decía «el flujo está escrito y no se ha ejecutado nunca», y
dejó de ser cierto hace decenas de corridas; se corrige aquí porque una fuente de verdad que subestima lo probado
engaña igual que una que lo exagera. El flujo **se ejecuta**: certificaciones integrales de diez fragmentos,
corridas del nivel 2 en cuatro y corridas focalizadas. Lo que sigue sin poder comprobarse desde el contenedor es
otra cosa y más estrecha: **los artefactos no se pueden descargar** --viven en un host que la red de este entorno
rechaza con 403, confirmado sobre tres artefactos no expirados--, y por eso `TD-485` subió los identificadores de
las pruebas fallidas al informe que se **imprime**, que es lo único que un log deja leer.

---

## 5.1 Cobertura omitida, conciliada (2026-12-20)

Una suite verde con omisiones silenciosas no es una suite verde: dice que lo que corrió pasó, no que corriera lo que
debía. **Medido sobre la corrida de confirmación de la Enmienda 4** (626 de 627 archivos, 15 510 pruebas, 0 fallas,
0 errores), las **262 omisiones** se reparten así, leídas de los JUnit XML y agrupadas por su propio mensaje:

| nº | motivo declarado por la prueba | clase | estado |
|---|---|---|---|
| 160 | «needs MRS_CORE_CERTIFICATION_PREVIEW: the Amendment-4 lineage is still a CANDIDATE» | **configuración** | **defecto, reparado**: la condición pasó a ser el estado real del linaje; 219 pruebas vuelven a correr y una guarda impide que la bandera vuelva a la condición de un salto |
| 30 | «this case does not describe a patient who is free of pain» | condición del caso | correcta: la prueba no aplica a ese caso, y el caso lo declara |
| 25 | «this case inherits the family's arrival pain» | condición del caso | correcta, lo mismo |
| 20 | «MRS_TEST_POSTGRES_URL is not set» | **configuración** | **hueco cerrado y demostrado**: PostgreSQL 16 y `psycopg` 3 están en la imagen, así que se levanta uno desechable y las pruebas corren — **24 pasan en 57 s** contra una base real, en cinco archivos. Ninguna corrida de nivel 3 las había ejercitado nunca |
| 18 | «the saved demonstration encounter is not present in this checkout» | dato ausente | **declarado**: `local-data/demo_2026-09-22/...` es un encuentro guardado que no se commitea, porque no se commitean datos reales. Cerrarlo exigiría violar esa regla, así que no se cierra |
| 9 | registros generados por otro código (P3-388, tres motivos distintos: 2+2+1), guiones de órdenes retenidas (2), un hueco conocido del lector (1), un caso que no existe (1) | declarados | correctos: cada uno nombra su motivo y su decisión |

**La suma, comprobada:** 160 + 30 + 25 + 20 + 18 + 9 = **262**. Una versión anterior de esta tabla escribió 8 en la
última fila y sumaba 261: el recuento por mensaje da **seis** motivos con menos de diez casos cada uno —2, 2, 2, 1, 1,
1— y no cinco. El error era de esta tabla, no de la corrida.

**Las 20 omitidas y las 24 que pasan, aclarado.** No son la misma cuenta y conviene decirlo: los cinco archivos
que nombran `MRS_TEST_POSTGRES_URL` contienen **24** pruebas en total. **20** exigen la base y son exactamente las que
la corrida omitía; las otras **4** corren siempre, porque usan SQLite o no tocan la base. Con el servidor levantado
pasan las 24, de las cuales las 20 antes omitidas son las que ganaron cobertura. Por archivo: el guardia de envío
10/10 (72 s), la integridad del almacén 5/5, el banco de imágenes 4/4, la llegada neutra 1 de 4, y el guardia del
archivo de secretos 0 de 1.

**Lo que esto cambia en la política.** Una omisión por **configuración** es un defecto de la verificación, no un
estado del código: se repara o se cierra. Las dos que había están resueltas —la bandera, reparada; Postgres,
cerrable con `scripts/postgres_desechable.sh`, que arranca el servidor, exporta la URL y lo borra al terminar—. Las
omisiones por **condición del caso** son correctas y no se tocan. La única que queda abierta es la del encuentro
guardado, y queda abierta **a propósito**: la regla de no commitear datos reales pesa más que dieciocho pruebas.

**Resuelto el 2026-12-21: el nivel 3 levanta su propio PostgreSQL.** `verificacion.py` arranca un cluster
desechable antes de repartir el trabajo, crea **una base por archivo** que lo pida —aislamiento, porque varios de
esos archivos borran y recrean sus tablas y pueden caer en particiones distintas—, pasa a cada uno su propia
`MRS_TEST_POSTGRES_URL` y **destruye el cluster al terminar**, pase lo que pase. Medido sobre los tres archivos de
Postgres: antes 19 omitidas, ahora **19 pasan en 88 s**, `postgres: LEVANTADO`, tres bases, y el directorio del
cluster ya no existe al acabar.

**Y una corrida con omisiones por configuración ya no es satisfactoria.** El informe cuenta aparte las omisiones cuyo
motivo nombra una variable de entorno (`omitidas_por_configuracion`) y **`ok` exige que sean cero**. Comprobado en los
dos sentidos: con el servidor, 19 pruebas y 0 omisiones de esa clase, `ok: true`; apuntando el ejecutor a unos
binarios que no existen, las mismas 19 se omiten, `postgres: SIN_BINARIOS` y **`ok: false`**, aunque no haya ni una
falla ni un error y el manifiesto cierre. Una prueba obligatoria que no corrió es un defecto de la verificación, no un
verde.

## 6. La demostración

La comparación medida entre el ejecutor anterior y el nuevo, sobre el mismo commit y el mismo subconjunto, está en
`docs/revision/VERIFICACION_DEMOSTRACION.md`. Lo medido, en dos subconjuntos del mismo commit `cb222d2`:

| Subconjunto | Archivos | Pruebas | Anterior | Nuevo (frío) | Nuevo (tibio) |
|---|---:|---:|---:|---:|---:|
| `test_phase2_*.py` | 11 | 363 | 53 s | **43 s** (−19 %) | — |
| `test_phase3_t*.py` | 24 | 1 107 | 1 022 s | 743 s (−27 %) | **642 s (−37 %)** |

Mismas pruebas, mismos resultados, y además conciliadas una por una contra el manifiesto.

**No se declara ninguna mejora que no esté medida.** En particular, el ahorro sobre la suite completa **no está
medido**: con el ejecutor anterior se intentó cuatro veces sin resultado utilizable y con el nuevo todavía no se
ha intentado. Y el hallazgo que ningún reparto puede arreglar: `test_phase3_turn_page.py` vale **564 s** él
solo, el 37 % de su subconjunto, y fija el piso de cualquier esquema de un proceso por archivo.
