# Acceso al encuentro experimental del núcleo común

Cómo abrir, con las manos, el laboratorio del candidato: los dos pacientes de hemorragia digestiva
sostenidos por la fisiología común. Todo lo que sigue está **medido en este árbol**, no supuesto.

Este documento no concede ninguna autoridad. El laboratorio es un entorno **explícitamente experimental**:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, la séptima enmienda sigue `CANDIDATE`, y estar disponible
no otorga autoridad de producción.

## 1. La configuración exacta, medida

La puerta (`candidate_lab.decide`) exige **cinco** condiciones a la vez. Medidas una por una:

| variable | valor exacto | por qué |
|---|---|---|
| `MRS_CANDIDATE_LAB` | `on` | la bandera del modo; cualquier otro valor no lo pide |
| `MRS_PHASE3_SHADOW` | `shadow_compare` | el núcleo corre en sombra comparada |
| `MRS_PHASE3_SHADOW_FAMILIES` | `gi_bleed` | la familia debe nombrarse; sin nombrarla no abre |
| `MRS_OFFLINE_CASES` | `1` | **exactamente `1`**, no `on`: el laboratorio corre sólo casos del banco escritos |
| `MRS_CANDIDATE_LAB_STORE` | una ruta **absoluta** a un **directorio que ya existe** | la evidencia de cada trayectoria necesita dónde quedar |

Las dos trampas, las dos medidas: `MRS_OFFLINE_CASES=on` **no sirve** (la condición compara contra `1`), y una
ruta cuyo directorio no existe **tampoco** (la puerta no crea nada; devuelve
`is not an existing directory`).

Con las cinco: `enabled = True`, `access = GRANTED`, `configuration_complete = True`, y **ninguna condición
pendiente**.

## 2. Que la puerta muerde, comprobado de uno en uno

Quitando **cada** variable por separado, el laboratorio **se cierra**:

| se quita | resultado |
|---|---|
| `MRS_CANDIDATE_LAB` | cerrado |
| `MRS_PHASE3_SHADOW` | cerrado |
| `MRS_OFFLINE_CASES` | cerrado |
| `MRS_CANDIDATE_LAB_STORE` | cerrado |

Y además se cierra, con la configuración completa, en los tres casos que importan:

| situación | resultado |
|---|---|
| `on_cloud = True` | **cerrado** |
| la bandera llega desde `secrets` | **cerrado** |
| el papel de quien entra es `resident` | **cerrado** |

Con la bandera **ausente**, `app.py` **ni siquiera importa el paquete**: el import vive dentro del `if`.

## 3. La consecuencia que cambia la respuesta: en la nube no se puede

La tercera fila de la segunda tabla es el hallazgo de este documento. **El laboratorio se niega a abrir en la
nube**, por diseño y no por accidente: la puerta pregunta por `on_cloud` y refusa. Y la bandera tampoco puede
llegar desde `secrets`, que es como se configuran las variables en Streamlit Cloud.

Por lo tanto, **el encuentro experimental no se puede probar en el despliegue de la nube**, y hacerlo posible
exigiría **relajar una guarda**. No se hace: el mandato vigente prohíbe relajar guardas para acelerar el trabajo,
prohíbe que la vista previa de certificación se convierta en un interruptor de producción, y exige que el entorno
experimental no habilite ni eluda las compuertas de la autoridad real. `demo-estable` y su despliegue quedan
intactos y separados de esto.

La vía concreta es, pues, **local**: un proceso en la máquina de quien revisa, que es exactamente lo que el
entorno docente de revisión ya hacía («sólo desarrollo, un solo proceso»).

## 4. El comando

**La vía corta, y la que recomiendo**: el laboratorio trae su propio lanzador, que dibuja **exactamente la
misma página** y no obliga a montar cuentas ni a tener papel docente. Desde la raíz del repositorio:

```bash
MRS_CANDIDATE_LAB=on MRS_PHASE3_SHADOW=shadow_compare MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$(mktemp -d)" python3.11 -m streamlit run candidate_lab/launch.py
```

Después: **Open the encounter** → escribir la orden → **Send**.

- Para **ver moverse** los cinco campos: consulta de gastroenterología, 1 L de salino, 2 unidades de glóbulos,
  reevaluar a los 30 minutos.
- Para ver **el otro lado**, el curso sin tratar: `Reassess in 120 minutes.` como única orden.

**No es una puerta trasera, y está comprobado por dos pruebas**: una dibuja ese mismo archivo —de modo que lo que
se prueba es lo que se abre— y la otra comprueba que con una bandera de autoridad nombrada **se niega, enumera el
problema y no ofrece botón**, y que ningún módulo de la aplicación lo importa.

## 4 bis. La vía larga, por la aplicación completa

Desde la raíz del repositorio, en la rama autorizada:

```bash
mkdir -p ~/mrs-evidencia-laboratorio
MRS_CANDIDATE_LAB=on \
MRS_PHASE3_SHADOW=shadow_compare \
MRS_PHASE3_SHADOW_FAMILIES=gi_bleed \
MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$HOME/mrs-evidencia-laboratorio" \
  python3.11 -m streamlit run app.py
```

Después, entrar con una cuenta cuyo papel sea docente: con papel de residente la puerta refusa.

El intérprete de referencia del proyecto es **CPython 3.11**. Con otro intérprete el encuentro puede fallar por
razones ajenas al laboratorio.

## 5. Qué se va a ver, y qué no

Medido sobre el laboratorio tal como está publicado, para que nadie espere de más:

Los cinco campos de la etapa del 2026-12-30 **entraron**: tres se mueven y dos se declaran con su razón.

| campo | qué hace | medido |
|---|---|---|
| **hemoglobina** | **se mueve** | transfundir 2 unidades la sube de 6,700 a **8,463** g/dL; 1 L de cristaloide la **baja** a 6,529; sin órdenes, 6,605 |
| **consciencia** | **se mueve** | sin tratar 0 → 1 → 2 en los minutos 31 y 91; reanimado y con la fuente controlada, **plana en 0** |
| **control de la fuente** | **se mueve** | la pérdida pasa de 2,4625 a **0,25 mL/min** al minuto 60; sin interconsulta la lectura **dice** que nunca se controló, en vez de dejar un hueco |
| **equilibrio ácido-base** | **declarado**, como testigo | el núcleo lo **rechaza para este perfil** y lo dice dentro de la celda; el testigo corre aparte y **nunca rellena las celdas del paciente** |
| **lactato** | **declarado**, con su razón | recorre las cuatro posiciones de su banda y da **un solo valor a un decimal**; lo que lo bloquea no es esa constante |

De los once invariantes, los vacíos pasaron de **seis a uno**.

Tres hallazgos que conviene leer antes de sacar conclusiones de lo que se ve en pantalla:

- **Sangrar casi no mueve la concentración de hemoglobina**, y eso **no es un defecto**: una hemorragia se lleva
  volumen y glóbulos a la vez, y lo único que diluye es el relleno de plasma.
- **La saturación no cae por una hemoglobina que baja** (D3): con la hemoglobina cayendo, la SpO₂ tiene **un solo
  valor distinto** en 120 minutos, y lo mismo en los cuatro brazos.
- **Lo que mueve la consciencia es la presión y la saturación**, no el canal neurológico común: ese canal vale
  **0,0000 en los 120 minutos** de los dos brazos y los dos casos.

**Un campo que aparece y no se mueve promete algo que no cumple**, así que los dos que no se mueven lo dicen en la
celda. Y el techo de esta familia **ya no es técnico**: de los ocho campos que siguen faltando, tres están negados
por `GI-D3`, cuatro son etiquetas que el núcleo no produce y uno es el nivel de consciencia. **Ninguno se
desbloquea con más plomería**: hacen falta decisiones clínicas.

## 6. Lo que una sesión aquí no demuestra

- No demuestra que el linaje real acepte la séptima enmienda: las mediciones del núcleo corren bajo la **vista
  previa de certificación**, porque la etapa es `CANDIDATE`.
- No es validación clínica ni educativa de ninguna magnitud.
- No es el piloto con residentes, que sigue **pospuesto**.
- La evidencia que quede en el directorio nombrado es de **desarrollo**: datos sintéticos, sin política
  institucional de retención, que sigue pendiente por decisión expresa.

## 7. Decisiones del 2026-12-29 que este documento registra

- **Retención de fluidos (C-D12).** Queda ratificada como **referencia del comportamiento vigente** la
  configuración que la autoridad **ejecuta hoy**: la de `runtime_pressure_snapshot` (retención **3,516 %**,
  semivida **42,0 min**). El otro núcleo medido, el de `runtime_authority_pair` (**5,000 %**, semivida
  **20,8 min**), queda como **candidato comparativo**, registrado y legible. Esto resuelve cuál de los dos es la
  referencia; **no** valida clínicamente ninguna de las dos, y la diferencia medida entre ellas sigue siendo
  material: con la misma orden daban **PAM 33 frente a PAM 72** a las dos horas.
- **TR-4 y TR-5** quedan ratificados en los términos ya autorizados. La neutralidad de la compuerta de consciencia
  sigue siendo **transitoria** y no una afirmación fisiológica definitiva.
