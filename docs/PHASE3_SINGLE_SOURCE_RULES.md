# Fase 3 · Las dos reglas de fuente única del núcleo, las consecuencias de encender el ácido-base de GI, y `MECH-D1` bajo tres distinciones (2026-12-22)

**Estado: medición y verificación formal de una regla ya existente. Ninguna magnitud elegida, ningún dueño de
coordenada escogido, ningún testigo elegido, nada encendido, ningún registro sellado modificado.**
Rama `phase-3-coord-d1`, desde `d5a9f11` (`phase-2-amendment-5-common-mechanisms`).
Arnés: `test_single_source_rules_analysis.py`. Pruebas: `test_coord_d1.py` (**23**, verdes con la vista previa de
certificación; **23 saltadas** sin ella, por el portón de linaje).

Encargo (decisión docente del 2026-12-22), literal: *«Autorizo documentar y verificar formalmente la regla de
reemplazo de la frecuencia respiratoria como mecanismo de fuente única. No autorizo todavía cambiar la fisiología
ácido-base de la familia GI bajo autoridad de desarrollo sin evaluar sus consecuencias.»* Y, para `MECH-D1`:
*«Distingue entre el esfuerzo compensatorio, la reserva fisiológica remanente y el déficit funcional que produce
manifestaciones clínicas. No asumas que un paciente compensado carece de carga fisiológica ni que toda compensación
implica necesariamente compromiso observable. Compara K1, K2 y K3 bajo estas definiciones y prepara una recomendación
fundamentada.»*

**Qué es y qué no es.** Todo corre **fuera de** `clinical_core/` y **sólo lee**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue
en `False`, nada cambia lo que ve el residente, ninguna pantalla importa el arnés, nada se persiste y no hay IA. La
fisiología ácido-base de GI **no se encendió**: sus consecuencias se midieron sobre una copia local de prueba, y una
prueba comprueba después que los seis perfiles publicados siguen idénticos campo a campo y que GI sigue siendo
`clinical_core.derived.DEFAULT_PROFILE` bit a bit.

---

## 0 · La respuesta, en cinco frases

**El núcleo tiene dos reglas de fuente única escritas a mano, y las dos quedan verificadas por identidad.** `derive`
devuelve **exactamente** una de las dos cuentas metabólicas de la frecuencia respiratoria —la del ácido en cinco
familias, la del lactato en la hemorragia digestiva, 366 de 366 minutos— y **exactamente** el nivel de la Enmienda 2
cuando está declarada, no el máximo compuesto con las escaleras directas de PAS y SpO₂.

**Y la identidad no es vacua, porque las dos cuentas difieren: de 0,0009 a 19,7116 /min.** Una **suma** de las dos se
aparta al menos **6,0 /min** de lo que `derive` devuelve, en toda familia y todo minuto. Lo que la identidad **no**
distingue se declara: un **máximo** coincide con el reemplazo en **48 de 366** minutos, todos en ACS y en el opioide,
donde el gap es menor de 1,6 /min y la cuenta del ácido resulta ser la mayor.

**Encender el ácido-base en GI cambia una sola cosa observable, y cuesta más de lo que parece.** Sobre la copia de
control: cambia **sólo** `respiratory_rate`, hasta **+1,2543 /min** (varón de 57) y **+1,1966 /min** (mujer de 72) al
minuto 60, en 59 de 61 minutos, y el digesto de la trayectoria cambia. El coste no está en las magnitudes —hay **una
sola** fisiología ácido-base en el repositorio y las cinco familias que la declaran la declaran **idéntica**— sino en
dónde habría que tocarla: **GI no tiene perfil propio**, corre `DEFAULT_PROFILE` del núcleo con **0** campos de
diferencia.

**Las tres distinciones de la persona docente son medibles, y la medición las refina.** Las cuatro bandas posibles
existen en las corridas certificadas, incluidos **120 minutos** de paciente compensado **con** carga. Pero dentro de un
canal el esfuerzo y el remanente son **una sola libertad** leída por los dos extremos (identidad exacta en 610 de 610
minutos); se separan **entre** canales, y el déficit sí es independiente del esfuerzo.

**Recomendación de `MECH-D1`: los datos no obligan a ninguna de las tres, y sí excluyen decidirla sobre evidencia de
GI.** La familia con autoridad viva corre con reserva de extracción 1,0 —«el modelo previo a P2I-2P conservado como
omisión neutra, no un valor fisiológico», dice el propio núcleo—, así que allí K1 y K3 dan lo mismo: **el mecanismo en
discusión no existe en la familia desde la que se decidiría**. La fila queda abierta.

---

## 1 · Qué es una regla de reemplazo, y por qué hacía falta verificarla

El núcleo tiene dos lugares donde **dos** cuentas distintas podrían llegar al **mismo** campo observable, y en los dos
escribe a mano que una **reemplaza** a la otra en vez de componerse con ella:

| regla | campo que protege | las dos cuentas | interruptor |
|---|---|---|---|
| `RESPIRATORY_RATE_SINGLE_METABOLIC_ACCOUNT` | `respiratory_rate` | P2K-1, el impulso metabólico del **lactato** · P2K-2, el impulso respiratorio del **ácido** | `derived.acid_base_active(profile)` |
| `CONSCIOUSNESS_SINGLE_NEUROLOGIC_ACCOUNT` | `consciousness_level` | las **escaleras directas** de PAS y SpO₂ · el estado neurológico compuesto de `PHASE2_AMENDMENT_2` | `profile.amendment_2 is not None` |

Las dos son garantías de **una única fuente de verdad por campo observable**, y ninguna estaba medida antes del ciclo
de la compuerta general. El sitio de cada una **no se escribe a mano**: se busca por AST dentro de `derive`, y la
lectura comprueba además que cada una es una **reasignación simple** y que la expresión asignada **no nombra** la
variable que reemplaza. Si alguien convirtiera cualquiera de las dos en una composición —`rr = rr + algo`,
`level = max(level, algo)`— dejaría de serlo y la prueba lo vería.

### 1.1 Cómo se verifica: por identidad, y con el gap que la hace no vacua

Una regla de reemplazo se verifica preguntando si lo que el núcleo devuelve **es** una de las dos cuentas, calculadas
por separado de sus propias funciones. Una identidad falla ante **cualquier** composición. Pero una identidad sólo
demuestra algo si las dos cuentas **difieren**: si coincidieran, reemplazo y composición darían el mismo número y la
prueba pasaría sin decir nada. Por eso el gap se mide y se publica **junto a** la identidad, y donde el gap se cierra
la prueba lo declara en vez de pasar.

---

## 2 · La regla de la frecuencia respiratoria, medida

### 2.1 Exactamente una cuenta, en las seis familias

| familia | fisiología ácido-base declarada | `derive` = cuenta del lactato | `derive` = cuenta del ácido |
|---|---|---|---|
| `acs` | sí | 0/61 | **61/61** |
| `asthma` | sí | 0/61 | **61/61** |
| `opioid` | sí | 1/61 | **61/61** |
| `pulmonary_edema` | sí | 0/61 | **61/61** |
| `pulmonary_embolism` | sí | 0/61 | **61/61** |
| **`gi_bleed`** | **no** | **61/61** | 0/61 |

**366 minutos medidos, exactamente una cuenta en cada uno, nunca dos y nunca cero.** El `1/61` del opioide es el único
minuto de las seis familias en que las dos cuentas **coinciden** en valor: allí la identidad se cumple por los dos
lados y no distingue nada, y queda contado como tal.

### 2.2 El control negativo: qué daría cada composición

| familia | las dos cuentas difieren en | distancia mínima de la **suma** | del **máximo** | de la **media** |
|---|---|---|---|---|
| `acs` | 0,000907 – 1,556944 | 22,909564 | **0,0** | 0,000454 |
| `asthma` | 9,881755 – 14,000000 | 25,881755 | 9,881755 | 4,940878 |
| `opioid` | 0,000000 – 1,558434 | **6,0** | **0,0** | 0,0 |
| `pulmonary_edema` | 15,916569 – 19,711600 | 33,327799 | 15,916569 | 7,958284 |
| `pulmonary_embolism` | 2,679057 – 6,469585 | 27,345480 | 2,679057 | 1,339528 |

**Lo que la identidad excluye en todos los minutos: la suma**, por al menos **6,0 /min**. **Lo que no excluye y se
declara**: un **máximo** coincide con el reemplazo en **48 de los 366** minutos —todos en ACS y en el opioide, las dos
familias donde el gap es menor de 1,6 /min y la cuenta del ácido es la mayor de las dos—, y en esos 48 minutos la
identidad **no** distingue reemplazo de máximo. En los otros **318** sí. Una **media** coincide en **1**.

Es el alcance exacto de lo verificado y se escribe tal cual: la regla está verificada como *no es una suma* en todo
minuto, y como *no es un máximo* en 318 de 366. Distinguirla de un máximo en los 48 restantes exigiría un estado donde
la cuenta del lactato sea la mayor, y ninguna de las diez corridas certificadas lo tiene.

---

## 3 · La segunda regla: la consciencia

El núcleo escribe que, con la Enmienda 2 declarada, *«las escaleras directas de PAS y SpO₂ son duplicativas y ya no
alcanzan la consciencia»*. Medido con el testigo de desarrollo `CENTER_REFERENCE` **como control** —el que ya está
declarado y ratificado sólo para experimentos de desarrollo; no se elige nada y el perfil publicado sigue con
`amendment_2 = None`—:

| escalera | sonda | con el perfil **publicado** | con la copia de **control** |
|---|---|---|---|
| presión (PAS) | `gi_bleed_57m`, `P × 0,7` | el nivel **se mueve** | el nivel **no se mueve** |
| oxigenación (SpO₂) | `pulmonary_edema_58m`, `G × 6,0` | el nivel **se mueve** | el nivel **no se mueve** |

Y la identidad, en su **propio** minuto buscado —el primero donde el máximo compuesto difiere del nivel de la
enmienda, porque donde coinciden la identidad no demostraría nada—:

| escalera | minuto | `derive` | la enmienda sola | escalera PAS | escalera SpO₂ | **máximo compuesto** |
|---|---|---|---|---|---|---|
| oxigenación | 0 | **0** | 0 | 0 | 1 | **1** |
| presión | 31 | **0** | 0 | 1 | 0 | **1** |

`derive` devuelve el nivel de la enmienda y **no** el compuesto. Las dos reglas, por fin medidas.

> **Un defecto de la propia medida, reparado antes de publicar.** La primera versión fijaba el minuto de la sonda en
> 45. Al minuto 45 el edema ya estaba en el nivel 2 **por la propia escalera**, así que la sonda no lo movía y la
> medición no demostraba nada; y el minuto 0 de la hemorragia tenía el máximo compuesto igual al de la enmienda, así
> que la identidad era vacua allí. Ahora los **dos** minutos se **buscan** con un criterio declarado —el primero, en
> orden, que cumple lo que cada mitad necesita— y la prueba comprueba que se buscaron y no se fijaron.

---

## 4 · Las consecuencias de encender el ácido-base en GI, medidas sin encender nada

La persona docente autorizó documentar la regla y **no** autorizó cambiar la fisiología ácido-base de GI: pidió
evaluar sus consecuencias. Aquí se miden sobre una **copia local de prueba** del perfil —la misma técnica de control
que la barrida de ablación de la matriz—, y una prueba comprueba después que nada quedó encendido.

### 4.1 No hay que elegir magnitudes: hay una sola fisiología ácido-base

| qué | medido |
|---|---|
| fisiologías ácido-base **distintas** declaradas en el repositorio | **1** |
| el triple, idéntico en las cinco que lo declaran | `deficit_to_acid_gain = 0,16166666666666665` · `acid_clearance_tau_min = 120,0` · `acid_to_drive_gain = 2,0` |
| familias **sin** ella | **1**: `gi_bleed` |

El núcleo exige las tres juntas o ninguna (*«declara su ganancia de producción de ácido, su tiempo de aclaramiento y
su ganancia impulso juntos, o ninguno»*). Como las cinco coinciden exactamente, **la pregunta abierta no es qué
magnitudes usaría GI: es si GI corre la que ya existe.**

### 4.2 Dónde habría que tocar: GI no tiene perfil propio

| familia | campos que difieren del perfil por omisión del núcleo |
|---|---|
| `acs` | 12 |
| `asthma` | 16 |
| `opioid` | 13 |
| `pulmonary_edema` | 15 |
| `pulmonary_embolism` | 15 |
| **`gi_bleed`** | **0** |

`gi_bleed` **es** `clinical_core.derived.DEFAULT_PROFILE`, bit a bit. Encender su ácido-base no es un cambio de
adaptador de familia, porque GI no tiene uno: o se edita el perfil por omisión del **núcleo** —lo que mueve su
digesto, obliga a re-certificar el linaje, a re-ligar cada concesión viva, y lo enciende para **todo** consumidor del
perfil por omisión— o se le da a GI su **primer perfil propio**, que es exactamente la decisión `FAM-D1`.

### 4.3 Qué cambiaría en la trayectoria

| caso | campos derivados que cambian | FR al minuto 60 | diferencia máxima | minutos que cambian | digesto |
|---|---|---|---|---|---|
| `gi_bleed_57m` | **sólo** `respiratory_rate` | 26,1649 → **27,4193** | **+1,2543 /min** (minuto 60) | 59 / 61 | cambia |
| `gi_bleed_72f` | **sólo** `respiratory_rate` | 24,2226 → **25,4193** | **+1,1966 /min** (minuto 60) | 59 / 61 | cambia |

La presión, la frecuencia cardíaca, la SpO₂, el relleno capilar, el lactato y la consciencia quedan **idénticos**. El
cambio es de una sola variable y de poco más de un ciclo respiratorio por minuto al final de la hora.

### 4.4 Qué dejaría de reproducirse

| qué | medido |
|---|---|
| registros sellados de `docs/revision/` escaneados | **142** |
| que **nombran** `gi_bleed` | **92** |
| que además traen una frecuencia respiratoria | **22** |
| que **guardan la FR del núcleo** de GI | **3** (`PHASE3_GI_STAGE_3B_REVIEW_SET` y sus dos sucesores) |
| valores de FR del núcleo almacenados en ellos | **480** (160 por representación) |

Los tres son el conjunto de revisión docente de la etapa 3B: las veinte trayectorias «como un solo cuadro clínico».
Con la fisiología ácido-base encendida, **480 valores almacenados dejarían de reproducirse desde el código**, y por el
contrato de versionado de registros históricos eso exige un **registro sucesor**, no una corrección.

### 4.5 Qué dice la concesión viva, y qué calla

| qué | medido |
|---|---|
| concesión viva | `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V9`, versión **9** |
| modo de autoridad | `PRESSURE_ONLY` |
| dominio concedido | `('sbp', 'dbp', 'map')` |
| dominios excluidos | `('consciousness', 'mental_status', 'collapse', 'terminal', 'pulse', 'oxygenation', 'lactate', 'hb')` |
| `respiratory_rate` en el dominio | **no** |
| `respiratory_rate` en las exclusiones | **no** |
| linaje que la concesión liga | `PHASE2_AMENDMENT_5`, digesto `4cf26c7d…` |

**La frecuencia respiratoria no está ni concedida ni excluida.** El dominio es una lista de permiso de tres campos de
presión, de modo que bajo la autoridad viva la FR que ve el residente la pone el motor heredado: el cambio sería
**invisible en la página** y visible en la **sombra** y en los **registros sellados de desarrollo**. Si ese silencio
significa «no concedido» —la lectura segura, porque el dominio es una lista de permiso— o es un hueco de la concesión
es una decisión docente, y la cláusula del encargo (*«sin evaluar sus consecuencias»*) es exactamente lo que esta
sección existe para satisfacer.

---

## 5 · `MECH-D1` bajo las tres distinciones

### 5.1 Las tres, definidas operacionalmente y en **dos canales que nunca se suman**

Sumar un índice de extracción con latidos por minuto sería exactamente la doble cuenta que este ciclo existe para
evitar, así que cada canal da su propio par y los dos se reportan por separado.

| | canal de **extracción** (índice) | canal **cronotrópico** (lpm) |
|---|---|---|
| **esfuerzo compensatorio** | `max(0, min(demanda/entrega, reserva) − 1)`: la extracción reclutada por encima de la normal | `sympathetic_increment(...)`: el incremento de frecuencia sinusal ya conseguido |
| **reserva remanente** | `max(0, reserva − max(1, min(demanda/entrega, reserva)))` | `sinus_rate_reserve(...) − sympathetic_increment(...)` |
| **déficit funcional** | `effective_oxygen_deficit(demanda, entrega, reserva)` | no hay déficit cronotrópico declarado en el núcleo |

Ninguna magnitud nueva y ninguna constante nueva: las cinco primitivas salen del núcleo y una prueba lo comprueba.

### 5.2 Las cuatro bandas existen, y la primera advertencia queda medida

| banda | minutos | corridas |
|---|---|---|
| en reposo, con reserva y sin déficit | **248** | `asthma` ×2, `opioid` ×2, y el primer minuto de las tres que arrancan compensadas |
| **compensado CON carga** (esfuerzo > 0, reserva > 0, déficit = 0) | **120** | `pulmonary_edema_58m` (60/61) · `pulmonary_embolism_33f` (60/61) |
| agotado (esfuerzo al techo, déficit > 0) | **122** | `acs_70f_left_main` (61/61) · `pulmonary_embolism_61m` (61/61) |
| **déficit SIN capacidad compensatoria modelada** | **120** | `gi_bleed_57m` (60/61) · `gi_bleed_72f` (60/61) |

*«No asumas que un paciente compensado carece de carga fisiológica»*: **medido y cierto**. Hay 120 minutos
certificados con esfuerzo compensatorio y reserva remanente y **sin** déficit funcional. No es un caso límite: son 60
de los 61 minutos de dos corridas.

### 5.3 Son distinguibles, y la medición **refina** la distinción

| lectura | medido | veredicto |
|---|---|---|
| dentro de un canal, ¿esfuerzo y remanente son dos cantidades? | la identidad `esfuerzo + remanente = capacidad` se cumple en **610 / 610** minutos, en los **dos** canales | **no**: son **una sola libertad** leída por los dos extremos |
| ¿se separan **entre** canales? | **122** minutos con la extracción **agotada** (remanente 0) y el cronotropismo casi intacto — ACS minuto 0: remanente de extracción 0,0 y **83,16 lpm** cronotrópicos libres, 12,46 % gastado | **sí**, y es la situación que «reserva remanente» tiene que poder nombrar |
| ¿el déficit es función del esfuerzo? | 4 corridas con el **mismo** esfuerzo y déficits distintos — ACS con esfuerzo 1,5 y déficits 0,150000 / 0,151417 / 0,153001 | **no**: el déficit es independiente |

Esto **corrige** la distinción en vez de asentir a ella: de las tres, dentro de un canal hay **dos** cantidades
independientes y no tres —la capacidad recrutada y la demanda no cubierta—, y «reserva remanente» sólo es una tercera
cosa **a través de canales**. La distinción docente se sostiene, y se sostiene por una razón distinta de la que
parecía: no porque esfuerzo y remanente midan cosas distintas, sino porque un paciente **gasta canales distintos a
ritmos distintos**.

### 5.4 Y la segunda advertencia, medida en las dos direcciones

| cantidad | coordenada de estado que la lleva | alcanza al residente |
|---|---|---|
| esfuerzo **cronotrópico** | `aux.sympathetic_drive` | **sí** — es la taquicardia que ve |
| déficit funcional | `D` (y la carga ácida donde está declarada) | **sí** — lactato y FR |
| esfuerzo de **extracción** | ninguna: `min(demanda/entrega, reserva)` no es un campo del estado | **no** |
| reserva remanente | ninguna: es una constante del perfil o un ancla | **no** |

*«Ni que toda compensación implica necesariamente compromiso observable»*: **medido y cierto, y en los dos sentidos a
la vez**. La compensación es **observable en un canal e invisible en el otro**. El mapa de alcance se **reutiliza** del
ciclo anterior y no se vuelve a medir.

### 5.5 K1, K2 y K3 bajo las tres

| opción | ¿ve el esfuerzo? | ¿ve la reserva remanente? | ¿ve el déficit funcional? | qué afirma **del paciente** | coste (citado) |
|---|---|---|---|---|---|
| **K1** la reserva la posee | **no** | **no** | **sí** | mientras quede reserva, la compensación por extracción **protege** la presión parcial tisular: la carga cerebral empieza donde empieza el déficit y no antes | 0,000000 en los 301 minutos de las dos hemorragias con la reserva neutra de 1,0 |
| **K2** el gradiente la posee | **sí** | **sí** | **sí** | la reserva remanente **deja de ser una propiedad del paciente** y pasa a ser función de su saturación del minuto: las tres se vuelven una, leída del gradiente | R2 `DIFFUSION_FLOOR` y la rampa leen la misma constante, así que componerlas es el gradiente dos veces; y mover la reserva mueve el umbral del déficit, la deuda, el lactato y la FR en **toda** familia migrada |
| **K3** ninguna la posee | **no** | **no** | **no** | la presión parcial tisular no tiene relación declarada con ninguna de las tres: la capa cerebral lee sólo la saturación absoluta y la ODC | la rampa pierde el flujo, la hemoglobina y la demanda, y cae a 0,000000 en ACS y en las dos hemorragias |
| ~~K0~~ | — | — | — | las dos como cargas independientes | **es la doble cuenta** |

### 5.6 Recomendación fundamentada — y la fila queda **abierta**

**Veredicto: los datos no obligan a ninguna de las tres, y sí excluyen decidirla sobre evidencia de la hemorragia
digestiva.**

1. **Por qué no obligan.** Las dos advertencias de la persona docente quedan medidas y son ciertas a la vez: existe el
   paciente compensado **con** carga (120 minutos) y la compensación llega al residente por un canal y no por el otro.
   Ninguna de las tres opciones queda excluida por eso. K1 afirma que la carga compensada no tiene consecuencia
   **cerebral**, y esos 120 minutos no lo refutan: hoy **ninguna capa ejecutable lee la rampa**, así que las tres
   dejan la trayectoria observable exactamente igual.
2. **Qué sí excluyen.** Decidirla mirando GI. Su reserva de extracción vale **1,0** —el propio núcleo la llama «el
   modelo previo a P2I-2P conservado como omisión neutra, no un valor fisiológico»—, así que en las dos hemorragias el
   esfuerzo de extracción y la reserva remanente valen **0 en todos los minutos** y **K1 y K3 dan lo mismo**. La
   familia con autoridad viva de desarrollo es precisamente aquella en la que el mecanismo en discusión **no existe**.
3. **Qué mediría la diferencia.** Las dos únicas corridas que pasan tiempo en la banda de carga compensada:
   `pulmonary_edema/pulmonary_edema_58m` y `pulmonary_embolism/pulmonary_embolism_33f`. La pregunta clínica, ya
   concreta, es si la carga compensada **por extracción** tiene consecuencia cerebral **en esos dos pacientes**, con
   `pulmonary_edema` recorriendo la región entera (déficit 0,0 y gradiente hasta 0,109048, citado).
4. **Y una opción que no debería ir en el mismo paquete.** **K2 es separable de K1 y K3 y no debería decidirse con
   ellas**: es la única que cambia la fisiología **ejecutable** de toda familia migrada, porque convierte la reserva en
   una función del minuto y con ella mueve el umbral del déficit, la deuda, el lactato y la frecuencia respiratoria.
   K1 y K3 sólo cambian una lectura candidata que nada ejecutable lee. Decidirlas juntas mezclaría una decisión de
   modelado cerebral con un cambio de la fisiología de seis familias.

**No se elige** (`CHOSEN_COORDINATE_OWNER is None`, y una prueba lo fija). La decisión sigue siendo docente y la fila
queda en estado pendiente.

---

## 6 · Verificación

Corrida en el worktree `phase-3-coord-d1`, desde `d5a9f11`. La máquina estaba compartida con otras tres líneas, de
modo que los tiempos de pared no son los de un equipo en reposo.

| qué | resultado |
|---|---|
| `test_coord_d1.py` **con** la vista previa de certificación | **23 pasan** (9,7 s) |
| el mismo archivo **sin** la vista previa | **23 se saltan** (0,97 s; el portón de linaje, en sus dos alcances) |
| `test_mechanism_matrix.py` tras la corrección fechada de su §6.4 | **37 pasan** (18,7 s) |
| `test_shared_coordinates.py` (la compuerta general del ciclo anterior, que este arnés reutiliza) | **34 pasan** |
| `test_shadow_core_isolation.py` + `test_phase3_tone_review_records.py` | **25 pasan** |
| `python3 run_regressions.py` | **PASS: 56 / 56 activas**; 10 retiradas |

Línea de órdenes:

```
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \
    -p test_core_certification_preview test_coord_d1.py
```

**No se lanzó ninguna corrida de `test_clinical_core_*.py`**, por el aviso de entorno: siete de esos archivos pasan en
este contenedor y fallan en CI por lo que parece una diferencia de último bit en `math.exp`/`log`/`tanh`, y ese rojo
no pertenece a esta línea.

---

## 7 · Lo que NO se hizo y lo que NO queda demostrado

Sin fisiología nueva. Sin magnitud elegida ni calibrada. Sin dueño de coordenada escogido. Sin testigo elegido —el
`CENTER_REFERENCE` de la Enmienda 2 se usa como **control** de una regla de reemplazo, nunca como candidato—. Sin
tocar `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado de `docs/revision/` (se
**leen** para contar, y la única edición de documento es la **corrección fechada** de la §6.4 de
`docs/PHASE3_MECHANISM_MATRIX.md`, que no es un registro sellado y conserva lo que decía). Sin abrir la Enmienda 6 ni
modificar la 5. Sin ampliar ninguna autoridad. Sin encender la fisiología ácido-base de GI. Sin IA, sin persistir
nada, sin pantallas.

**Lo que NO está demostrado:**

- **que la regla de la FR no sea un máximo**, en 48 de los 366 minutos. La identidad lo excluye en 318; en los 48 de
  ACS y el opioide, donde la cuenta del ácido es la mayor por menos de 1,6 /min, reemplazo y máximo dan el mismo
  número. Ninguna de las diez corridas certificadas tiene un estado donde la cuenta del lactato sea la mayor, que es
  lo que haría falta para cerrarlo (`TD-220`);
- **que encender el ácido-base en GI sea clínicamente correcto, ni incorrecto.** Se midió qué cambiaría, no si debe
  cambiar. Y lo medido es el efecto de **una** copia de control a 60 minutos: el experimento de autoridad viva corre
  hasta 240 y no se midió ahí;
- **que los 92 registros sellados que nombran `gi_bleed` dependan de su fisiología.** El censo cuenta nombres; sólo de
  **3** se demostró que guardan la FR del núcleo. De los otros 89 se afirma dónde habría que mirar, no que fallen;
- **que la FR esté «no concedida» por la concesión viva.** La concesión no la nombra en ninguna de sus dos listas, y
  cuál de las dos lecturas vale es una decisión docente (`TD-221`);
- **que las tres distinciones agoten la compensación del núcleo.** Se midieron **dos** canales —extracción y
  cronotropismo—; el tono vascular y la precarga también son capacidad compensatoria y **no** se midieron
  (`TD-222`);
- **que la banda de carga compensada sea representativa.** Son 120 minutos de **dos** corridas de las diez, y las dos
  son familias respiratorias;
- **cualquier validación humana**: ninguna persona docente ha revisado nada de esto.
