# Fase 14 · Sustitución efectiva: el motor heredado deja de gobernar la presión de la hemorragia digestiva

**Qué es esto.** La inversión que el Mandato Maestro Definitivo del 2026-12-31 autoriza en su apartado 3: que la
autoridad de cada dominio se resuelva **antes** de calcular la evolución del turno y que el motor heredado **deje de
gobernar** los dominios transferidos, en vez de calcularlos y ser corregido después.

**Qué NO es.** No es una validación clínica, ni una revisión docente, ni una certificación, ni una ampliación de
autoridad, ni una actualización de la cifra de la matriz de GI. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`,
`clinical_core/` no se tocó, el lector congelado no se tocó, `family_engine.py` **no se editó**, ninguna concesión ni
instantánea se movió y ningún registro sellado se reescribió. La capa vive detrás de una bandera de proceso **apagada
por omisión**.

---

## 1 · Lo que se midió primero, antes de tocar nada

La matriz de GI dice, en las 26 filas, que ningún mecanismo heredado se ha retirado, y dice por qué:

> «donde hay autoridad, ésta **escribe encima** del refresco del motor (`runtime_authority.AuthoritySite._reassertion`)
> y no lo sustituye, de modo que un encuentro sin autoridad vuelve a ver el mecanismo heredado entero»

Eso se midió en la **página real**, con la configuración de desarrollo autorizada de la autoridad viva de presión de GI
y la vista previa de certificación de la octava enmienda, sobre `gi_bleed_57m`, recorriendo un encuentro completo de
cinco turnos (una pregunta, una espera de 10 minutos, una vía, una transfusión y una espera de 20 minutos):

| Lo medido | Cifra |
|---|---|
| Sitios del motor heredado que escriben el dominio en `state["observable"]` | **1** función, `family_engine.py::_surface` (tres líneas: la normal, la del paro y la de FV) |
| Llamadas reales a `_surface` en el recorrido | **38** — una por **minuto simulado** |
| Minutos que la autoridad comprometió | **4**: 2, 12, 17 y 37 |
| Reposiciones de `_reassertion` sobre el refresco del motor | **1** |
| Lecturas del dominio transferido que el motor heredado hace **del estado** | **17** líneas |

La forma del problema, en una frase: **el motor heredado calcula y escribe la presión del paciente una vez por minuto,
y la autoridad sólo reemplaza el último valor de cada turno.** No es una autoridad que gobierne la fisiología: es una
corrección aplicada al final.

El orden dentro de un turno, medido y no supuesto: el turno heredado **no evoluciona el estado real**.
`execute_family_bundle` hace `candidate = deepcopy(state)`, evoluciona el candidato llamando `_surface(candidate)` una
vez por minuto y termina con `state.clear(); state.update(candidate)`. Después de eso —y sólo después— la autoridad
mira el minuto y devuelve un estado preparado que la página instala.

---

## 2 · La inversión: `substitution_site`

Una capa nueva, en un **paquete** (no un módulo raíz: el censo de módulos raíz sigue en 370), que el único cruce
declarado `runtime_authority.authority_turn` compone alrededor del turno que la página ya abría.

Por qué ahí y no en `app.py`: porque `app.py` ya entra en ese contexto **antes** de llamar a `execute_bundle`, en las
cuatro rutas por las que el reloj se mueve (`order_turn`, `history_question`, `history_topic`, `examination`). La
propiedad del dominio se resuelve exactamente donde el mandato la pide, y **`app.py` no se modificó**.

Y la capa **no importa la autoridad**. Las cuatro cosas que necesita —la clave del sitio, cómo abrirlo, la
derivación de la media y la especificación del dominio registrado— llegan **inyectadas** en `AuthorityPort` desde
`runtime_authority.authority_turn`, que es el módulo que ya *es* el cruce declarado. No es una elegancia: la guarda
`test_shadow_core_isolation::test_cutting_the_shadow_bridge_restores_the_phase2_isolation_exactly` declara que **de la
aplicación sólo `app.py` cruza** hacia la autoridad, y con el `import` midió exactamente eso —`['app.py',
'substitution_site/__init__.py']`—. La guarda tiene razón: se invirtió la dependencia en vez de aflojarla, y la lista
blanca de `import` de la capa quedó **más estricta** que antes, sin `runtime_authority`. Sin el puerto, la derivación
devuelve `None`: no hay fórmula de repuesto ni número inventado.

### 2.1 · La sucesión declarada del contrato

El contrato que cambia es quién puede escribir `state["observable"]`. Se declara como sucesión
(`OBSERVABLE_WRITE_CONTRACT`), nunca se muta en silencio:

* **V1**, el del cierre: `state["observable"]` es un diccionario llano; cualquier capa escribe cualquier campo y
  **gana el último que escribe**. La autoridad escribía después del motor heredado, y por eso ganaba.
* **V2**, esta etapa: dentro de una **ventana de evolución declarada** y sólo para los campos de un dominio
  transferido, la única escritura que aterriza es la que pasa por la **puerta**. Toda otra se descarta y se
  **registra con su sitio de llamada**.

La V1 se reconstruye desde la V2 sin ambigüedad y eso **se prueba**, no se afirma: `OwnedObservable` con `owned=()` o
con la ventana cerrada es un `dict`, método por método (`test_a2`, `test_a3`).

### 2.2 · Las decisiones que la medición obligó a tomar

Las tres fueron hallazgos de la página real, no diseño previo:

1. **La ventana viaja con la copia profunda.** Con la ventana puesta a cero en las copias, la primera medición dio
   **cero** escrituras rechazadas y la sustitución no sustituía nada: el motor evoluciona un `deepcopy` y devuelve sus
   claves con `state.clear(); state.update(candidate)`, así que el objeto que el motor escribe es un **descendiente**
   del que la capa instaló, y es el mismo turno.
2. **La media arterial se deriva en el momento del intento, no al abrir el turno.** El estado llega **sin** `map`
   —quien lo creaba era el primer `_surface`— y `_surface` deriva `state["hidden"]["effective_map"]` de `o["map"]` en
   su línea siguiente, así que sin la clave levanta `KeyError`. Sembrarlo al abrir el turno deja de ser una llegada
   intacta y la sombra se niega a mapearla (`observable.map live 65 / arrival None`). Lo que se escribe en su lugar es
   `runtime_authority.derived_map`, **la misma** derivación que la pantalla hace y que el commit de la autoridad
   escribe: no se elige ni se inventa ningún número.
3. **El veredicto tuvo que aprender a reconocer la derivación que escribe la propia capa.** El detector acusó de
   fuga el `map` derivado en el brazo `substitute` del control negativo —y tenía razón en sospechar: alguien había
   escrito un campo del dominio sin que la autoridad lo comprometiera—. El camino nuevo es **estrecho a propósito**:
   el valor se **recomputa** al cerrar y tiene que coincidir exactamente, el campo tiene que estar en el conjunto que
   la capa anotó al escribirlo, tiene que haber estado **ausente** al abrir —una derivación nunca sustituye un valor
   que ya existía— y todos los demás campos con dueño tienen que valer lo que valían. Las tres direcciones que
   muerden están probadas: un número puesto a mano por la puerta, un campo con dueño movido y una media que ya venía
   en la llegada.
4. **La propiedad se pide en la ruta de tiempo clínico también.** En esa ruta el sitio todavía no existe cuando la
   página abre el turno, así que la primera pregunta dejaba sus dos minutos de presión heredada sin cubrir. La capa
   pide el sitio ahí, que es idempotente y sólo ocurre cuando su bandera nombra un modo.

### 2.3 · Los tres veredictos de cierre de turno, y el cuarto que acusa

Al cerrar cada turno la capa **verifica** contra el registro de la propia autoridad y publica su veredicto:

| Veredicto | Qué significa |
|---|---|
| `CORE_GOVERNED` | el dominio vale **exactamente** el candidato escrito de la autoridad en este turno |
| `CARRIED_FROM_THE_START_OF_THE_TURN` | nada se comprometió y el dominio vale lo que valía al abrir |
| `WITHHELD_AND_ABSENT` | el núcleo no escribió y el campo **no está** (el control negativo) |
| `LEGACY_VALUE_LEAKED_INTO_A_TRANSFERRED_DOMAIN` | cualquier otra cosa: el detector honesto de que la sustitución está incompleta |

El cuarto no se promete: se mide en cada cierre de turno, y en el recorrido completo **no aparece**.

---

## 3 · La demostración: trazas de ejecución y controles negativos

### 3.1 · El mismo recorrido, con la capa y sin ella

Página real, mismo caso, mismo guion, misma configuración de desarrollo autorizada:

| | capa apagada (el árbol por omisión) | capa puesta |
|---|---|---|
| Llamadas a `family_engine._surface` | 38 | **38** (el motor sigue calculando) |
| Escrituras heredadas del dominio que **aterrizan** | 38 | **0** |
| Escrituras heredadas del dominio **rechazadas y registradas** | 0 | **114** (38 × 3 campos) |
| Sitio del que vienen todas ellas, leído del intérprete | — | **`family_engine.py::_surface`** |
| Reposiciones de `_reassertion` | **1** | **0** |
| Minutos comprometidos por la autoridad | 2, 12, 17, 37 | **los mismos** |
| Presión que el residente lee, paso a paso | 87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76 | **idéntica** |

Las dos últimas filas importan tanto como las otras. Que el residente vea **exactamente el mismo paciente** es lo que
demuestra que el núcleo ya producía ese número y que las 38 escrituras heredadas eran material de sobrescritura. Si el
número hubiera cambiado, la medición demostraría otra cosa.

Y la fila de `_reassertion` es el titular: **el mecanismo de sobrescritura deja de dispararse porque ya no hay nada
que reponer.** Eso es la diferencia entre sustituir y corregir, medida en una llamada real.

### 3.2 · El control negativo: si el núcleo no escribe, el valor no aparece

Rompedor declarado y acotado: `AuthoritySite.minute` no prepara ningún estado —el núcleo no escribe—. Nada más se
toca. Tres brazos sobre la página real:

| Brazo | Qué queda en el dominio | Qué demuestra |
|---|---|---|
| **capa apagada** | un número, **movido** respecto de la llegada, con el reloj avanzado | hoy el valor aparece igual: lo calculó el motor heredado. La autoridad sólo lo estaba **corrigiendo** |
| **`substitute`** | los dos números de la llegada, más la media **derivada** de ellos | la escritura heredada no aterriza: lo que queda no es lo que el motor calculó en este turno |
| **`withheld`** | **nada**: ningún campo del dominio está presente | la sustitución es efectiva. Es la única prueba que distingue sustituir de corregir |

Y lo que el control **no** demuestra, declarado porque se midió: comparar los números de los dos primeros brazos no
distingue nada. En el primer turno **coinciden** —el motor heredado no mueve la presión en esos dos minutos y su media
sale de la misma fórmula que la derivación declarada—, y así salió al medirlo. Lo que distingue es la **ausencia** del
campo en el tercer brazo, nunca su valor. El propio control lo dice de sí mismo
(`numbers_alone_distinguish_off_from_substitute`, `what_distinguishes`) y la prueba se lo exige.

### 3.3 · El hallazgo duro del control, declarado y no reparado

En el modo del control, el primer turno cierra sin presión —que es lo que el control pide— y el **segundo turno no
puede correr**: `family_engine._surface` deriva `state["hidden"]["effective_map"]` de `o["map"]` y sin la clave levanta
`KeyError: 'map'`. Está medido con su excepción de página capturada.

Lo que demuestra es que el motor heredado sigue **acoplado** al dominio transferido por una lectura del estado.
Retirarla es trabajo de la etapa que retire el mecanismo —una edición de `family_engine.py`, que es un módulo
sellado—, no de la que invierte el orden de la escritura. Queda en `TD-2053`.

---

## 4 · La octava comprobación

El mandato añade, sobre las siete que ya existían, ésta: *«Demostrar que el mecanismo heredado correspondiente dejó de
gobernar el dominio transferido»*. Está implementada en `test_real_session_integration_analysis.py` como
`C8_SUSTITUCION`, con las mismas reglas que las otras siete: una declaración por sujeto, las dos direcciones medidas y
su propio rompedor.

Dos cosas la hacen distinta, y las dos están declaradas:

* **No es de un lector, es de un DOMINIO.** Los once sujetos del laboratorio la dispensan, con una razón que se
  **mide**: ninguno declara un dominio transferido, y el laboratorio se niega por su propia compuerta a correr en un
  proceso que nombre una bandera de autoridad (comprobado llamando a su propia decisión con la bandera puesta). Hay un
  sujeto nuevo, `gi_pressure_domain`, que es el único al que se le exige.
* **Corre su propia sesión real.** La del laboratorio no sirve por lo anterior, así que la octava abre la **página** y
  recorre el encuentro completo, con la capa y sin ella, más el control negativo.

Sus siete condiciones, cada una con su nombre para que una que falle diga cuál es: la capa instalada en **todos** los
turnos del recorrido; ni una escritura heredada del dominio que aterrice; que **todas** las rechazadas vengan del motor
heredado; que la sobrescritura deje de dispararse; que el residente vea el mismo paciente; que el valor que llega a la
**pantalla** sea el candidato escrito del núcleo; y que con el núcleo impedido de escribir el valor **no aparezca**.

Su rompedor no hubo que inventarlo: **es el árbol por omisión**. Con la capa apagada la octava dice que el mecanismo
heredado sigue gobernando, y nombra qué condiciones faltan.

---

## 5 · La cifra: medida, **no** actualizada

El mandato lo pide con estas palabras: *«No las actualices sin evidencia de integración efectiva»*. Así queda:

* **La cifra de la matriz sigue en 0 de 26.** La capa exige su propia bandera de proceso, apagada por omisión, además
  de la configuración de desarrollo autorizada completa. Con la bandera apagada no se instala nada y el árbol se
  comporta como se comportaba, así que la matriz sigue leyendo «sobrescrito, no sustituido». `TD-2050`.
* **Y cuando la evidencia valga, valdrá para cuatro filas, no para 26.** Medido: sólo `sbp`, `dbp`, `map` y
  `arterial_pressure` declaran la sobrescritura como su motivo. Las otras 22 no tienen autoridad de ninguna clase: su
  motivo es otro y esta capa no las toca.
* **Nada de lo que esta etapa hace cuenta como integración fisiológica bajo el apartado 33 del mandato** salvo lo que
  está medido arriba: no se aumentó el número de pruebas como logro, no se reparó el ejecutor, no se registró ningún
  adaptador, no se calculó ninguna cantidad que nadie lee, no se mostró ninguna etiqueta sin gobernar su fuente y, muy
  en particular, **no se sobrescribió ningún resultado del heredado**: eso es exactamente lo que se retiró.

---

## 6 · Alcance, límites y deuda

* Alcance: **un** dominio (la presión de GI, el único con autoridad viva; `perfusion` está registrado y **no** vivo) y
  los dos casos que la concesión nombra, de los cuales la octava recorre uno (`TD-2054`).
* La ventana cubre el turno y, después del commit, el estado vuelve a ser un diccionario llano porque la autoridad
  construye uno nuevo. No es una fuga hoy y está medido por qué (`TD-2051`).
* El motor heredado sigue usando su propia presión **dentro** de `_surface` para la escalera del estado mental y el
  ancla del nivel de presión: influencia heredada indirecta, medida y no reparada (`TD-2052`).
* Sin el dominio en el estado el motor heredado no puede correr (`TD-2053`).
* Ninguna de estas configuraciones es validación clínica, y ninguna persona docente ha revisado nada de esto.

Rojos que **no** son de esta etapa, clasificados corriendo el mismo conjunto de 34 archivos sobre el árbol base
`1bce2769`, con la misma vista previa y el mismo orden, y comparando: los cuatro controles negativos de
`test_phase12_gi_matrix` (`test_d1`, `test_d2`, `test_d4`, `test_h1`), `test_phase4_opioid_consolidation::test_a3`,
`test_phase5_routing_priority::test_d1` y `::test_d3`, y los dos errores de preparación de
`test_phase3_site_isolation` (`test_k3`, `test_k4`), que quedan declarados en `TD-2055`. En el árbol base el conjunto
de rojos es **el mismo**. Y los diecisiete archivos de la vía del tono, que son rojos sin la vista previa por diseño,
dan **exactamente** lo mismo en los dos árboles: 23 fallas, 508 pasadas, 25 saltadas y 16 errores, con los mismos
nombres.

## 7 · Dónde está la evidencia

* La capa: `substitution_site/__init__.py`; el único cruce, `runtime_authority.authority_turn`.
* La medición y sus primitivas: `test_effective_substitution_analysis.py`.
* La demostración: `test_effective_substitution.py` (contrato, sesión real, controles negativos, aislamiento).
* La octava comprobación: `test_real_session_integration_analysis.py` y `test_real_session_integration.py`, bloque `F`.
* Cómo reproducirla:

```bash
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_8 python3.11 -m pytest -q -rs -p no:cacheprovider \
  -p test_core_certification_preview test_effective_substitution.py test_real_session_integration.py
```
