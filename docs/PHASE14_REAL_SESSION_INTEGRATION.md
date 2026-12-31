# Las siete comprobaciones de un lector dentro de una sesión real

**Fecha:** 2026-12-31 · **Rama:** `phase-14-real-integration` · **Deuda que cierra:** `TD-850`, `TD-864` y, en la
dirección segura, `TD-916` · **Deuda nueva:** `TD-1200` a `TD-1206`.

Este documento es **prosa**, no un documento generado: ninguna guarda lo compara byte a byte con un generador, y por
eso no está en `GENERADOS`. Lo que mide está en el código, no aquí.

## 0 · Qué autorizó esto, y qué no

El mandato del 2026-12-31 dice, con estas palabras:

> «Cada nuevo lector o escritor del laboratorio debe comprobarse **dentro de una sesión real. No basta con que pase
> su arnés aislado.** Autorizo generalizar las comprobaciones de: Existencia del lector. Disponibilidad del dato.
> Procedencia. Paso por la sesión. Escritura. Lectura en pantalla. Persistencia de la autoridad durante la
> evolución. **Ejecuta automáticamente el censo de lectores cuando una modificación pueda afectarlo.**»

Y el criterio que rige por encima de todo lo demás: **no confundas corregir pruebas con integrar fisiología.** Nada
de lo que hay aquí integra fisiología, aprueba una magnitud ni amplía una autoridad.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, el laboratorio sigue apagado por omisión y lo que ve un residente
no cambió.

## 1 · Por qué hacía falta: tres casos reales, no una preocupación

La forma del defecto está medida tres veces en este repositorio, y las tres veces el arnés aislado estaba **verde**:

1. **`TD-850`.** Las etiquetas de perfusión y la palabra del estado mental pasaban sus arneses y el panel las
   mostraba, y al abrir una sesión real devolvían **cero lecturas**: el atributo que el consumidor pide por nombre no
   existía, y la sesión caía a `{}` en silencio. Segunda causa en la misma deuda: el lector buscaba `crt_s` y
   `consciousness_level` entre los **canales de estado**, donde no están, porque son **derivados**.
2. **`TD-446`.** Una pantalla existía, estaba probada y **la aplicación no la alcanzaba**. Existir y ser alcanzable
   son dos cosas distintas, y una guarda que sólo mira si el módulo está no distingue entre ellas.
3. **Los tres `NameError` de `app.py`.** Llamadas a `_t(...)` en manejadores de error donde el nombre nunca existió:
   ninguna prueba recorría esos caminos con un fallo real.

## 2 · La primitiva: un sujeto, siete comprobaciones, una sesión

`test_real_session_integration_analysis.py` no es una colección de siete pruebas sueltas. Es una **primitiva**: se
declara un `Subject` —qué publica el lector, por qué atributo lo pide el consumidor, qué método de sesión lo entrega,
qué campos llevan su procedencia, en qué pantalla aparece, bajo qué clave se escribe, qué lector de autoridad lo
cubre— y las siete comprobaciones se le corren solas.

| # | Comprobación | Qué mide, exactamente |
|---|---|---|
| 1 | Existencia del lector | el atributo que el consumidor pide **por nombre** existe en la sesión de sombra |
| 2 | Disponibilidad del dato | el campo está en el estado **cuando el lector pregunta**, en la casa que declara |
| 3 | Procedencia | el valor lleva su origen y no se presenta como el de otro motor |
| 4 | Paso por la sesión | el valor atraviesa una `LabSession` real, con las variables en el entorno del **proceso** |
| 5 | Escritura | queda escrito, **una vez** y de forma idempotente, con el valor dentro |
| 6 | Lectura en pantalla | la pantalla existe, la aplicación **la alcanza**, y el texto que dibuja lo contiene |
| 7 | Persistencia de la autoridad | la declaración **sigue** al lector vivo en cada minuto, no sólo al abrir |

La sesión se abre **una vez** por módulo y las setenta lecturas salen de ahí: la tercera, la cuarta y la sexta miran
el mismo encuentro, no tres encuentros parecidos.

### 2.1 · Lo que sólo se ve dentro de una sesión real

`LabSession` recibe un diccionario de configuración, pero `pilot_acceptance.Encounter` lee **`os.environ`**. Pasar
las variables sólo en el diccionario hace que la compuerta las vea —la sesión no se niega por configuración— y que la
**sombra no se abra**. Un arnés que construyera el diccionario estaría probando otra cosa. Por eso la sonda usa
`monkeypatch.setenv`, y `test_d1` mide la otra mitad: con las variables sólo en el diccionario, la sesión rehúsa con
`the shadow session did not open`.

## 3 · Las dos direcciones, cruce por cruce

Una guarda que nunca ha fallado no está probada. Para cada cruce exigible hay **dos** pruebas: una que exige que la
guarda no muerda cuando el eslabón está, y otra que **rompe el eslabón a propósito** y exige que la guarda lo diga,
nombrando cuál. Los rompedores están declarados en `breaker_of` y `structural_breaker_of`, cada uno quita **un**
eslabón y deja los demás en pie, y ninguno toca un global de forma permanente.

| sujeto | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|
| `tone_support` | L | L | L | L | L | L | L |
| `acid_base` | L | L | L | L | L | L | L |
| `perfusion_labels` | L | L | L | L | L | L | L |
| `consciousness_word` | L | L | L | L | L | L | L |
| `state_channels` | L | L | **D** | L | L | L | L |
| `lactate_sensitivity` | L | L | L | L | L | L | L |
| `source_control_effect` | L | L | L | L | L | L | L |
| `replay_primitive` | L | **D** | **D** | L | L | **D** | L |
| `management_trace` | **D** | L | L | L | L | L | **D** |
| `adapter_point` | **D** | L | L | L | L | L | L |

**L** = enlazado y medido en las dos direcciones · **D** = dispensado con razón medida (`TD-1205`) · **X** = roto.
**70 cruces: 63 enlazados, 7 dispensados, 0 rotos.**

Una dispensa **no** cuenta como enlazada: es un tercer veredicto, y su razón se comprueba contra el árbol
(`waiver_problems`, `handle_problems`). Una dispensa cuya razón deja de cumplirse pone la guarda roja.

### 3.1 · Los rompedores, uno por uno

| comprobación | cómo se rompe | qué dice la guarda |
|---|---|---|
| 1 | el atributo que el consumidor pide no existe en la sombra | «… NO publica …» |
| 2 | la casa declarada es la equivocada (un derivado buscado entre los canales) | «… no está donde el lector lo busca» |
| 3 | el registro llega sin los campos que llevan su origen; para el registro determinista, la aplicación deja de leer con `NO_PROFILE`; para el punto, cae fuera de las cinco categorías | «… no lleva su origen» / «… ya no lee el registro con `NO_PROFILE`» / «… no cae en ninguna de las cinco categorías» |
| 4 | la capa declarada no publica el lector; para el registro, el intento deja de llevar sus eventos | «… no atraviesa la sesión» / «… no atraviesa el intento almacenado» |
| 5 | lo que el lector produjo no está en la evidencia escrita | «… NO está en la evidencia escrita» |
| 6 | la pantalla existe y la aplicación no la alcanza | «… EXISTE y NO es alcanzable desde `app.py`» |
| 7 | la autoridad se lee **una vez**, al abrir, y luego se repite (conducta); o la función por minuto no consulta el lector vivo en su cuerpo (estructura) | «… NO lo siguió» / «… no consulta …» |

La primera y la cuarta **comparten rotura**, y se dice en vez de disimularse: el eslabón que falta es el mismo y lo
que cambia es lo que cada comprobación ve de él. Esa coincidencia **es** `TD-850`.

El rompedor de la sexta no es un invento: `candidate_lab/launch.py` existe en el árbol y su propio módulo dice que
`app.py` no lo importa. El de la séptima por estructura tampoco: `candidate_lab/bedside.py::panel` es una función
real que construye el panel y no mira ningún registro de linaje.

## 4 · Qué eslabones estaban rotos de verdad

**Uno, y no estaba en el laboratorio: estaba en la maquinaria que decide qué verificar.**

`TD-1201` — el cierre de importaciones del censo de documentos derivados **truncaba en silencio**. Con el tope por
omisión de 400, `documentos_que_alimenta('candidate_lab/bedside.py')` devolvía `()` cuando la respuesta es
`('docs/PHASE12_GI_EFFECTIVE_MATRIX.md',)`, y `runtime_authority_pair.py` devolvía 0 documentos cuando alimenta 15.
De los 19 generadores, **17** daban un cierre distinto entre el tope y la convergencia. Como el selector pide la
guarda byte a byte de los documentos que una ruta alimenta, un diff que desincroniza un documento generado podía **no
pedir su guarda**. Reparado en la dirección que estrecha —se pide más, no menos—, con una caché por archivo que bajó
el coste de 21,0 s a 1,25 s.

**Los eslabones del laboratorio estaban todos en pie**, y eso también es un resultado. Los diez sujetos atraviesan la
sesión real, llevan su procedencia, se escriben una sola vez y llegan a una pantalla alcanzable. Lo que no había era
la **guarda**: hasta hoy, el undécimo lector podía repetir `TD-850` sin que nada lo dijera.

`TD-1206` — y uno más, que la guarda nueva se encontró a sí misma: la tercera comprobación daba `tone_support` roto
**sólo bajo la vista previa de certificación**. La causa no estaba en el dato: `core_lineage` es el veredicto del
linaje publicado verbatim, y vale **`None`** cuando no hay nada que objetar. Con el núcleo candidato leyendo como
certificado, el campo vale `None`, y la guarda —que exigía un valor verdadero— lo leyó como ausencia. Reparado en la
guarda: un campo de procedencia cuenta por su **clave**. El rompedor sigue mordiendo porque **quita la clave**.

Dos hallazgos más, declarados y **no** corregidos porque son decisión ajena: `TD-1204` (el efecto del control de la
fuente rehúsa en una corrida de laboratorio porque la regla heredada no espeja la hemostasia) y `TD-1202` (qué bloque
podría dejar de correr para `candidate_lab/` no está medido).

## 5 · El censo de lectores, automático

El mandato pide ejecutarlo «cuando una modificación pueda afectarlo», y eso se hizo **dentro** del selector que ya
existe, no con un mecanismo paralelo. `test_verification_blocks_analysis.py` tiene ahora un **sexto bloque**,
`BLOQUE_LECTORES`, que corre `test_real_session_integration.py` y `test_candidate_lab_witness_reach.py`.

Lo pide cuando el diff toca una ruta donde vive un lector o un escritor —`candidate_lab/`, `runtime_shadow.py`,
`runtime_shadow_families.py`, `runtime_tone_support.py`, `runtime_authority_pair.py`,
`runtime_pressure_snapshot.py`— o una de las tres rutas del registro determinista. Y **no** lo pide para un documento
de prosa, un arnés `test_`, `app.py` o el núcleo común. Las dos direcciones están medidas en la serie J de
`test_verification_blocks.py`, con nueve rutas reales que lo piden y seis que no. Una ruta que el selector no sabe
clasificar **también** lo pide, porque falla cerrado.

El censo mismo (`census_of_the_readers`) cierra las dos direcciones entre lo que el consumidor pide por nombre y lo
que está declarado: un lector nuevo sin declarar es `READER_ASKED_OF_THE_SHADOW_AND_NOT_DECLARED_IN_SUBJECTS`, y una
declaración que la fuente ya no pide es `DECLARED_BY_THE_CENSUS_BUT_NOT_ASKED_OF_THE_SHADOW`. Hoy: **9** lectores
pedidos, **8** declarados y **1** mango (`runner`), cuya razón también se mide.

## 6 · La frontera que el mandato nombra

«Hoy hay `MODEL_DERIVED` y la aplicación lee con `NO_PROFILE`: ésa es la frontera que no debe cruzarse.» Medida en
las dos direcciones, sobre el mismo registro: con el perfil de la aplicación, las procedencias son
`UNKNOWN 54 · OBSERVED 42 · AUTHORED 3 · RESIDENT_EXPRESSED 18` y **`MODEL_DERIVED` cero**; con un perfil declarado,
aparecen. Sin el control positivo, «cero valores del modelo» podría significar que la cuenta no sabe contarlos.

## 7 · Qué queda fuera del alcance de una guarda automática

Está en `TD-1200`, y se resume en una frase: las siete contestan a **«¿llega el valor?»** y a ninguna otra pregunta.
No dicen que la fisiología sea correcta, que una magnitud esté aprobada, que una persona docente haya revisado nada,
ni que el número sea bueno. Un lector puede tener sus siete eslabones verdes y estar calculando algo clínicamente
equivocado: lo único que eso significa es que el valor equivocado **llega de verdad** hasta la pantalla, con su
procedencia, en vez de no llegar.

Además: que la pantalla dibuje la etiqueta no dice que alguien entienda lo que lee —eso es revisión de UX y no se
automatiza—; la séptima es una **invariancia**, no un permiso; y la estrechez del censo (`TD-1203`) es deliberada,
porque una prohibición demasiado ancha ya tapó dos defectos reales durante horas.
