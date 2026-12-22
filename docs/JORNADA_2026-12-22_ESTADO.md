# Estado de la jornada de desarrollo autónomo del 2026-12-22

**Para qué existe.** El mandato de la jornada extendida pide «dejar un registro persistente de tareas completadas,
tareas activas y próximas tareas» y «conservar evidencia suficiente para retomar el trabajo ante un reinicio del
entorno». Esto es ese registro. Se actualiza al cerrar cada bloque; no sustituye al Decision File ni al registro de
deuda.

**Rama autorizada de la jornada:** `phase-2-amendment-5-common-mechanisms`.
**Cabeza al abrir este registro:** `d584aa9`.
**Base de las ramas de la jornada:** `86ba95f`.

---

## 1. Cerrado y verificado

| Bloque | Evidencia | Estado |
|---|---|---|
| Los **siete archivos de física** en el entorno de referencia | corrida `51040774320`: **455 pruebas, 0 fallas, 0 errores, 0 omitidas**; glibc 2.39, CPython 3.11.18, huella idéntica; compuerta **11 de 11** | **certificado técnicamente** para esos archivos, con vista previa |
| El **entorno de certificación de referencia** en CI | `runs-on: ubuntu-24.04`, CPython 3.11.18 exacta, `requirements-lock.txt`, comprobación de intérprete completo y compuerta de huella que falla cerrado; extendida a `nivel3` | implementado y verificado |
| El **factor de amplificación de `atanh`** | 23 de 25 casos mueven `y` 0–2 ULP; `acs_70f_left_main` la mueve **64**; el amplificador es la resta de `rows_at`, con razón **58,8** medida | verificado experimentalmente |
| La reparación de **`create_attempt`** | 17 pruebas en SQLite, 9 en PostgreSQL 16.15, 136 sobre los trece archivos del almacén; dos barreras, cada una protege sola | verificado experimentalmente |
| El **mecanismo de equivalencia multiplataforma** | 26 pruebas; veredicto ternario; **no declara ningún límite** y no escribe nada, comprobado por lectura del código | implementado y verificado |
| Las **cinco ramas del ciclo anterior**, integradas | 327 pruebas sobre el árbol fusionado + 56/56 regresiones; 351 módulos raíz; ids únicos | integrado en la rama, **no** en la aplicación |
| **Seis de las doce fallas** de la primera certificación integral | tres guardas de privacidad (texto del propio registro), dos pines que no se movieron con sus enmiendas, un documento generado desfasado | cerrado con causa medida |

## 1b. Las cuatro condiciones de la promoción de la Enmienda 5

El propio registro `docs/revision/PHASE2_AMENDMENT_5.json` declara qué exige certificarse. Dos están cumplidas:

| # | Condición | Estado |
|---|---|---|
| 1 | un nivel 3 sobre un candidato inmutable con 0 fallas y 0 errores y el manifiesto cerrado | **en curso**: corrida `51084603984` sobre `bc852e9` |
| 2 | las regresiones activas pasando | **cumplida: 56/56** sobre `bc852e9` |
| 3 | el cierre histórico y las enmiendas 1 a 4 recomputando desde el árbol vivo | **cumplida: 97 pruebas** |
| 4 | ninguna omisión por configuración, con PostgreSQL levantado por el ejecutor | se lee del informe de la 1 |

La plantilla del registro CERTIFIED es la de la Enmienda 4: `candidate_fingerprint`, `candidate_head`,
`candidate_tree`, `certified_core_digest`, `certified_on`, `earlier_runs`, `focused_evidence_before_the_suite`,
`full_suite`, `ran_through_a_container_restart`, `regressions`, `status`.

## 1c. Las quince fallas de la primera certificación integral, cerradas

Tres clases, y ninguna era de la física: tres guardas de privacidad que un texto del propio registro de deuda
disparaba; **cuatro censos escritos a mano** que se quedaron atrás (dos pines de enmienda, dos cadenas de versiones
de concesión); dos documentos generados desfasados; dos registros congelados cuya única deriva eran declaraciones de
parámetro nuevas —y que **no** se regeneraron, porque lo que afirman es histórico—; y cinco regresiones del informe
que sólo pasaban con los datos privados de una demostración.

## 2. Activo ahora mismo

*Actualizado a las 16:45 UTC del 2026-12-22.*

**Las ocho líneas están integradas.** `phase-5-integration` va por `4655774`; el **candidato final de certificación**
es `phase-5-certfix` en **`4e9a350`** (árbol `0a7fdc0`), publicado, y lleva además las dos reparaciones que la
certificación anterior destapó. Invariantes del candidato: **351** módulos raíz, **150** fuentes del núcleo, **145**
entradas del índice de registros con **0** problemas, **154** deudas sin repetidas.

| Proceso | Dónde | Qué decide |
|---|---|---|
| **Certificación integral** `51111548949` sobre `4e9a350` | CI, 10 fragmentos, entorno de referencia, con vista previa | las condiciones 1 y 4 de la promoción |
| Verificación del candidato en árbol **estable** | aquí: los cuatro archivos de la corrida invalidada, las regresiones y la reconstrucción del linaje | condiciones 2 y 3 sobre la cabeza final |
| **Nivel 2 + equivalencia multiplataforma** `51097656789` | CI, `ubuntu-latest` (glibc 2.43) | nada que certifique: mide en qué difiere una plataforma que **no** es la de referencia |
| **Sexta familia clínica** | agente, rama `phase-5-family6` | cuál es la sexta, **medida**, y su migración en sombra |

### 2z. El candidato corregido, y por qué hizo falta otro

La verificación en árbol **estable** del candidato `4e9a350` encontró un defecto **real**, no un artefacto: con los
dos cruces declarados cortados, la aplicación **sí** alcanzaba `clinical_core`, por
`app.py` → `curricular_chain` → tres módulos de **análisis de prueba** → el núcleo. Se cortó el camino retirando las
once líneas de `app.py` que cableaban la página curricular (`TD-446`) y se declaró `phase5_families` como paquete de
sólo desarrollo con una **barrera nueva** (`TD-447`). Candidato corregido: **`20758cf`**, en certificación
`51116568346`; la corrida `51111548949` se **canceló** porque iba a ser roja por esto.

La verificación de 63 archivos que invalidé se está repitiendo sobre un worktree **separado y fijado** en
`20758cf`, en estado *detached*, para que nada de lo que yo haga después pueda moverlo. Es la forma de hacerlo que
debí usar la primera vez.

### 2a. Una corrida propia que tuve que **invalidar**

La verificación de 63 archivos del radio de la reparación de la concesión terminó con **1 583 verdes, 4 rojos y 2
omitidas**, y **esos cuatro rojos no son evidencia de nada**: fusioné tres veces en ese mismo worktree mientras
corría (15:55, 15:56 y 16:01, con la corrida de 15:30 a 16:35). Es la regla del candidato estable de la propia skill,
y la rompí yo. Los cuatro archivos se relanzaron sobre el árbol estable; hasta que vuelvan, no se afirma nada sobre
ellos. **Lección operativa: no cambiar el árbol que una verificación está leyendo, ni para una fusión que parece
inocua.**

### 2b. El índice de registros, resuelto a mano en la fusión

Los dos ciclos que añadieron registros movieron el pin **desde el mismo valor**: GI lo llevó de 142 a 143 y el
segundo lote de enrutado de 142 a 144. El árbol fusionado tiene **145** entradas, así que el digesto no es el de
ninguno de los dos. Se resolvió como **unión comprobada entrada por entrada** —ninguna choca—, se recomputó
`ALL_ENTRIES_DIGEST` con `hr.entries_digest` (no a mano) y se conservaron **los dos motivos** anteriores más el de la
integración. `index_problems()` da **0**.

### 2b. La certificación integral `51084603984` cerró: el consolidado

| Cifra | Valor |
|---|---|
| Pruebas | **17 173** |
| Fallas | **1** |
| Errores | **0** |
| Omitidas | 65 (ninguna por configuración; `problemas: []`) |
| Manifiesto | **esperadas 16 898 · vistas 16 898 · faltan 0 · duplicadas 0 · inesperadas 0** → **cerrado** |
| Fragmentos | 8 en verde, 2 en rojo; todos `inmutable`, ninguno `sin_terminar` |

**Las dos fallas de fragmento, y su reparación**

| Falla | Qué era | Reparación |
|---|---|---|
| `test_phase3_pressure_grant::test_g13` (fragmento 3) | la reparación anterior del censo de concesiones hizo que `runtime_faculty_bundle` leyera **el registro**, y esa prueba protege que sólo la compuerta lo lea | el mapa `id → concesión` se calcula ahora **dentro** del módulo de la concesión (`GRANTS_BY_ID`). 45/45 en ese archivo, 184 en su vecindad, 177 en los consumidores del digesto de capa |
| fragmento 8 | **ninguna prueba falló**: 2 367 en verde y el trabajo rojo por el paso que revisa que los resultados no expongan credenciales, que marcó el **nombre** de una prueba que verifica que un URL con `token=private` se **rechace** | la exención de `TD-192` se escribió sobre el manifiesto y exige `::`; en un JUnit XML la prueba se nombra en dos atributos y ninguno lo lleva. Extendida a **ese sitio y ninguno más**, con cuatro contrapruebas. `TD-445` |

**Lección, por segunda vez en el día:** la primera reparación de un censo escrito a mano fue *derivarlo del
registro*, y eso rompió una garantía distinta. Derivar está bien; **de dónde** se deriva es parte de la garantía.

**Las cuatro condiciones de la promoción, al cierre de esa corrida**

| Condición | Estado |
|---|---|
| 1 · nivel 3 sobre candidato inmutable, 0 fallas, 0 errores, manifiesto cerrado | **a una prueba**, y esa prueba está reparada; el manifiesto ya cerró |
| 2 · regresiones activas pasando | **cumplida**: 56/56 |
| 3 · cierre histórico y Enmiendas 1 a 4 recomputando desde el árbol vivo | **cumplida**: 107 pruebas sobre la cabeza de certificación |
| 4 · ninguna omisión por configuración, PostgreSQL levantado | **cumplida**: `problemas: []`, 0 omisiones por configuración en los diez fragmentos |

## 3. Lo siguiente, por orden de impacto

1. Leer los 7 fragmentos que faltan de `51084603984`, reparar lo que aparezca y **relanzar la integral** sobre una
   cabeza nueva con `GRANTS_BY_ID` y lo que salga.
2. **Promoción técnica de la Enmienda 5** cuando se cumplan las cuatro condiciones —la 2 (56/56 regresiones) y la 3
   (97 pruebas de reconstrucción del linaje) ya están—, y **confirmación posterior sin vista previa**.
3. Integrar `phase-5-routing` y `phase-5-e2e` cuando informen, y escribir **una sola vez** la cláusula consolidada
   de `CLAUDE.md` con las frases que cada línea propuso.
4. El **informe consolidado** del apartado 10, con las ocho categorías, y el **paquete único de decisiones** para el
   regreso.

## 3b. Una lección medida: no cargar la máquina y verificar a la vez

El nivel 2 local se detuvo a propósito tras **tres archivos del núcleo expirados a 1 800,02 s con 0 pruebas
contadas**. La causa **no** es que el tiempo por archivo sea pequeño: en CI, con la misma configuración, el nivel 2
corrió 3 205 pruebas sin un solo tiempo de espera. Es **contención**, medida mientras ocurría: **4 núcleos**, carga
media **6,23 · 7,93 · 7,54** y **6** procesos de pytest a la vez, es decir la máquina sobresuscrita al doble por mis
propios agentes. Un archivo del núcleo que tarda entre 1 800 y 4 000 s en una máquina libre no cabe en 1 800 s así.

**Lo que NO se hizo, y es lo importante:** no se subió el tiempo de espera del nivel 2 en el flujo de CI. Habría
sido cambiar una garantía a partir de una medición tomada en un entorno que no la puede satisfacer. La certificación
pesada vive en CI, sobre ejecutores dedicados; la máquina local es de los agentes.

## 4. Cómo retomar tras un reinicio

- Todo lo publicado está en `origin`. Las ramas de la jornada llevan el prefijo `phase-5-`.
- La certificación en curso se lee con `gh api repos/nfpineda-sketch/management-reasoning-simulator/actions/runs/51058552169/jobs`.
- La vista previa de certificación se pide **dos veces**: la variable `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5`
  **y** el plugin `-p test_core_certification_preview`. Con una sola, el ejecutor falla cerrado.
- Los worktrees viven bajo el directorio de borradores de la sesión y **no sobreviven** a un reinicio del entorno:
  lo que sobrevive son las ramas publicadas.

## 5. Lo que no cambia

`COMMON_CORE_RUNTIME_AUTHORITY = False`. El piloto con residentes sigue **pospuesto**. Ningún marco curricular
aprobado y ninguna lectura curricular en pantalla. El lector, `clinical_core/`, los baselines, las concesiones, las
instantáneas y los registros sellados no se tocan. La IA nunca asigna.
