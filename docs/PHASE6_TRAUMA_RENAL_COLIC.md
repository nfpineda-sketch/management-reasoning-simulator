# Fase 6 · Trauma y cólico renal: lo que cada uno necesitaba, medido antes de construirlo

**Fecha:** 2026-12-28 · **Rama:** `clinical-encounter-v0.13` · **Deuda:** `TD-558`
**Estado:** candidato experimental, **apagado por omisión**, sin validación clínica ni educativa.

El punto 5 del mandato pide avanzar con trauma y cólico renal. Lo primero fue **medir**, porque las dos familias
resultaron necesitar cosas distintas, y sólo una de ellas admite código hoy.

## 1 · El hallazgo que abrió el trabajo

El núcleo común tiene desde `P2F-1` la casilla del déficit de volumen de llegada —`Anchors.reference_preload_fraction`,
«dónde se sentaría el paciente euvolémico en la curva de precarga»— y su propia documentación dice, literalmente, que
**ningún mecanismo la lee todavía**:

> `the arrival volume deficit is explicit; no mechanism reads it yet`

Al mismo tiempo, `TD-176` midió que los dos casos de **hemorragia digestiva no declaran severidad de llegada**, de modo
que la deuda compartida vale cero y los mecanismos, que existen y son de dos lados, se quedan sin entrada.

**La familia de trauma es la excepción medida**: sus dos casos declaran el déficit con número, en el propio caso.

| caso | déficit de llegada declarado | fuente | residual tras el control |
|---|---|---|---|
| `trauma_limb_hemorrhage_27m` | **0,14** | `external` 1,0 | 0,00 — un torniquete lo detiene |
| `trauma_hemothorax_41m` | **0,16** | `thoracic` 1,0 | 0,55 — un drenaje vacía el tórax, no cierra el vaso |

Así que trauma puede dar la entrada que a GI le faltaba, y el candidato no inventa fisiología: toma el número del caso
y lo pone en la casilla que el núcleo ya tiene, para que **la curva de precarga del núcleo** —la suya, no otra—
produzca la trayectoria.

## 2 · El lector candidato (`phase6_mechanisms/haemorrhage.py`)

`reference_preload_fraction()` es la **inversa exacta** de la cuenta que el núcleo ya hace
(`derived.arrival_volume_deficit`): si el núcleo calcula el déficit como `escala · (log1p(−llegada) −
log1p(−referencia))`, aquí se despeja la referencia. Es aritmética sobre la curva del núcleo, no un modelo nuevo, y la
prueba `test_b4` comprueba la ida y vuelta al valor del caso y que **nada más de las anclas cambia**.

**El único parámetro de esta capa es el cambio de unidades**, `ML_EQ_PER_ML_LOST`, entre los mL de sangre perdida del
caso y los mL-equivalentes de precarga efectiva del núcleo. Vale 1 **provisionalmente y no está elegido**;
`sensitivity()` lo mide con 0,7, 1,0 y 1,3 y comprueba que **no cambia el signo de ninguna respuesta clínica**: la
referencia euvolémica queda por encima de la llegada en los tres testigos, y el orden se conserva.

Todo lo demás se **lee** del motor heredado y se dice de dónde viene (`PROVENANCE`): el volumen circulante, la pérdida
por minuto de cada fuente, el residual de cada medida de control, el precio de la reposición y la ventana del ácido
tranexámico. Ninguno lo escribe esta capa, y el techo de la pérdida se **deriva** del diccionario del motor en vez de
copiarse, para que no pueda desviarse de él.

## 3 · Un defecto que el candidato encontró en sí mismo

La primera versión del curso daba, sin tratar, un déficit de **1,88** al minuto 60: 9 400 mL perdidos de un volumen de
5 000. Eso no es una trayectoria, es un estado fisiológicamente contradictorio. La reparación es la misma regla que la
transición terminal del colapso (`phase6_mechanisms/collapse.py`): **una frontera explícita**. El curso se detiene en
el primer minuto que alcanza la fracción de arresto que el motor heredado declara, y la nombra (`arrest_at`), en vez
de seguir acumulando un número sin sentido. `test_c1` lo mide sobre ocho combinaciones.

## 4 · Lo que cambia el desenlace, medido

Déficit al inicio, minuto del arresto y si lo evita. **Nada de esto está calibrado**: son los números declarados.

### Hemorragia externa del muslo (control completo disponible)

| manejo | arresto |
|---|---|
| sin tratar | minuto **13** |
| sólo 2 U de sangre al minuto 10 | minuto **17** |
| sólo 1 000 mL de cristaloide al minuto 5 | minuto **15** |
| sólo ácido tranexámico al minuto 2 | minuto **14** |
| **control de la fuente al minuto 5** | **no arresta** |
| control al 5 + 2 U al 10 | no arresta; termina **por debajo** del déficit de llegada (0,136 contra 0,140) |

El punto docente que el propio caso escribe —«la x de xABCDE va primero porque cada minuto gastado en otra cosa se mide
en sangre»— **sale de los números**, no de una regla escrita para producirlo: la sangre compra cuatro minutos, el
cristaloide dos y el ácido tranexámico uno.

### Hemotórax masivo (control parcial: residual 0,55)

| manejo | arresto |
|---|---|
| sin tratar | minuto **25** |
| sólo 2 U de sangre al 10 | minuto **33** |
| sólo cristaloide al 5 | minuto **29** |
| control de la fuente al minuto 5 | minuto **41** |
| control al 5 + 2 U al 10 | minuto **57** |

**Hallazgo material, abierto a decisión docente y no suavizado:** dentro de la hora modelada este caso **no tiene
ningún manejo que evite el arresto**. O eso es correcto —el caso dice que termina en un quirófano, y el drenaje no
cierra el vaso— o el residual de 0,55 es una magnitud que necesita revisión. `test_d2` lo deja medido; no lo arregla.

Es, además, una **lección clínica distinta desde el mismo mecanismo**: en una familia el control de la fuente resuelve,
en la otra sólo compra tiempo. Eso no se declaró: se midió.

## 5 · Cólico renal: lo que falta no es fisiología

Las dos variantes de la familia son dos cursos de una presentación, y el motor lo dice por escrito.

**El cólico no complicado no se deteriora, y es a propósito.** Su rama del motor no tiene paso: «el dolor es la
enfermedad y la analgesia es el tratamiento, y nada aquí debería inventar un declive para que el caso se sienta
urgente». No es un hueco que llenar.

**La pielonefritis obstructiva es una sepsis con fuente**, y la vía febril/distributiva **ya está migrada** al núcleo
(`phase5_families/febrile_infection.py`, familia `pneumonia` registrada). El caso declara exactamente dos cosas —el
lado y que está infectada— y nada más.

**Hallazgo material, la misma forma que `TD-352` en el edema pulmonar:** en la hora modelada el antibiótico **no hace
nada**.

- El motor declara que empieza **a los 60 minutos** de darlo (`elapsed_abx < 60` → efecto 0). Un encuentro de 60
  minutos no alcanza ese umbral **ni dándolo en el minuto 0**.
- Y aun en su máximo —la exposición está topada en 1— el efecto es **0,0022** contra un empeoramiento de **0,0032**: el
  tratamiento **frena el curso y no lo da vuelta**, que es lo que el propio comentario del motor dice que el caso pide
  ver.
- Lo que esta familia necesita es un **desenlace del control de la fuente que el motor nunca produce**: «a referral is
  recorded, never its result».

Así que el cólico renal **no abre una familia nueva en el núcleo** y **no recibe código hoy**: recibe una decisión
clínica planteada con sus números.

## 6 · Lo que esto NO es

Ninguna magnitud elegida ni calibrada. Ningún adaptador registrado (`trauma` y `renal_colic` siguen fuera de
`ADAPTERS` y de `PHASE5_REGISTERED_FAMILIES`). Ninguna pantalla lee nada de esto: `app.py` no importa
`phase6_mechanisms` (medido por AST). `clinical_core/` sin tocar, el lector sin tocar, las concesiones y las
instantáneas sin tocar. **La fórmula heredada no es la referencia fisiológica**: es el contraste, y el candidato **no
se calibró** para reproducirla. El motor heredado sigue siendo la única autoridad en tiempo de ejecución y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El piloto con residentes sigue pospuesto.

## 7 · Decisiones pendientes

1. **El residual torácico de 0,55**: si es correcto que un hemotórax drenado arreste igual dentro de la hora, o si la
   magnitud necesita revisión docente.
2. **El cambio de unidades `ML_EQ_PER_ML_LOST`**: 1,0 es provisional; la sensibilidad está medida y el valor no está
   elegido.
3. **Si el lector del déficit declarado se enciende**, y si entonces la hemorragia digestiva recibe también una
   severidad de llegada declarada —hoy no la tiene— o se queda sin ella por decisión.
4. **El desenlace del control de la fuente del cólico renal infectado**: hoy se registra la interconsulta y nunca su
   resultado. Darle un desenlace es una decisión clínica, no una reparación.
5. **El retraso de 60 minutos del antibiótico frente a un encuentro de 60 minutos**: si el umbral es correcto y el
   encuentro simplemente no lo alcanza, o si el encuentro debería poder mostrarlo.
