# Informe ANTES / DESPUÉS — jornada del 2026-12-31

Responde al apartado 10 del mandato «CIERRE DE DECISIONES PENDIENTES Y CONTINUIDAD NOCTURNA AUTÓNOMA».
Las cifras del ANTES están selladas en `docs/PHASE14_FOTO_ANTES_GI.json` (medida sobre `b5579ab0`, antes de
empezar); las del DESPUÉS se midieron sobre `a7379b8a` con los mismos lectores. Donde una cifra **no** se movió,
se dice, con la razón medida: el mandato prohíbe presentar como integración lo que es otra cosa.

## 1. La cifra que resume la jornada: la certificación

| corrida | candidato | pruebas | fallas |
|---|---|---|---|
| `52890315100` | `df689769` | 20 807 | 103 |
| `52903338329` | `bfb24674` | 21 275 | 119 |
| `52916939960` | `5af260fb` | 21 301 | 52 |
| `52929302777` | `4fce8529` | 21 532 | 41 |
| `52935444557` | `29ffd384` | 21 536 | 25 |
| `52944503332` | `65f248e2` | 21 597 | 28 |
| `52964842784` | `d20bc296` | 21 645 | **17** |

**103 → 25.** Las dos subidas **no son retrocesos de calidad** y las dos tienen causa medida: las 16 del pico de
119 son el costo de que la Enmienda 8 entrara en `clinical_core/` entre las dos corridas (seis de sus siete
causas eran pines que envejecieron ese mismo día), y las 3 de la última son el costo de registrar la duodécima
familia, que mueve censos que cuentan familias. **Integrar sube el número antes de bajarlo**, y es la tercera vez
en la noche que se mide el mismo patrón.

**Y la última lectura cierra la cuenta: las 17 que quedan no contienen ni un solo defecto.** El desglose suma
exacto y está medido archivo por archivo:

- **13 son los controles negativos mordiendo** bajo la vista previa, que es precisamente su trabajo: pasan sin
  ella y fallan con ella. Un control negativo rojo es una guarda funcionando.
- **3 son decisión docente declarada**: dos piden sellar un registro sucesor del tono y una avisa de que la
  demostración y el desarrollo se separaron —esa conviene que siga roja—.
- **1 tiene dueño conocido** y no es una falla propiamente: sin la vista previa da **error**, no falla, porque la
  compuerta del tono se niega a abrir con el núcleo activo en `CANDIDATE`.

**13 + 3 + 1 = 17.** De 103 a cero defectos, en seis lecturas. Lo que queda del nivel 3 **son decisiones, no
trabajo técnico**.

## 2. Observables de GI: las cinco clases, que no son lo mismo

El mandato prohíbe tratar como equivalentes cuatro cosas. La medición las separa en cinco, que es más fino:

| clase | ANTES | DESPUÉS | cuáles |
|---|---|---|---|
| producido por el núcleo (en sombra) | 9 | **9** | `sbp`, `dbp`, `map`, `hr`, `spo2`, `respiratory_rate`, `crt`, `hemoglobin_g_dl`, `lactate_mmol_l` |
| número del núcleo con **etiqueta heredada** | 3 | **3** | `extremities`, `mental_status`, `peripheral_perfusion` |
| el núcleo **se niega** para este perfil | 3 | **3** | `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` |
| el núcleo produce **otra** cantidad | 1 | **1** | `respiratory_support` |
| **no representado** por el núcleo | 1 | **1** | `work_of_breathing` |

*[P14-03, 2026-12-31 · `TD-1800`: **la última fila quedó vacía y la segunda pasó a cuatro.** `work_of_breathing` se
midió de nuevo y resultó alcanzable **por otra vía**: no por el canal de distrés del núcleo --que sigue vacío, con
sus cuatro mecanismos ausentes y la cifra de abajo intacta-- sino porque la carga respiratoria de **esta** familia es
su circulación, que la tabla de comparación certificada del núcleo declara `exact` contra `state.V`. El número es del
núcleo, la regla que lo vuelve palabra es la del motor heredado --llamada, no copiada-- y la palabra de autoría es la
del banco de casos. La clase es por tanto la misma que la de las otras tres etiquetas. **El denominador no se
maquilló**: `governed_now` sigue en **9** y los 17 campos siguen siendo 17; lo que sube de 9 a 10 es
`governed_now_including_pinned_labels`, que es otra cifra y se llama distinto a propósito. `respiratory_support`
**sigue sin ser alcanzable**, y ahora con su propia cifra: de las cuatro ramas de la fila **una** llega al núcleo, y
con una orden de VNI el motor heredado lleva su FiO₂ a 0,60 mientras el núcleo se queda en 0,21. Detalle y las dos
direcciones de la distinción soporte/respuesta: `docs/PHASE14_GI_RESPIRATORY_FIELDS.md` §5 y §6.]*

**El censo de GI no se movió, y la razón está medida en los dos casos que el mandato nombra:**

- **El tripleto ácido-base es alcanzable.** Diez de las once familias con adaptador declaran la misma terna de
  ganancias y GI es la única que la deja en nada; declararla movería **exactamente tres** campos y ninguno más.
  **No se declaró porque copiar el número de otra familia es elegir una magnitud para ésta**, y eso es `GI-D3`,
  una decisión clínica que el mandato reserva. Es la diferencia entre integrar fisiología y rellenar una casilla.
- **El canal de distrés sigue vacío, y ahora con la cifra:** el distrés respiratorio vale **0,0 en 23 de los 25**
  casos anclables y sólo se mueve en neumonía, así que escritor y lector coinciden en una sola familia. *[P14-03,
  2026-12-31: la **cifra de esta viñeta sigue siendo cierta y no se tocó**; lo que caducó es la conclusión que
  antes colgaba de ella —«`work_of_breathing` no es alcanzable hoy»—, que la nota fechada de arriba supera: el
  campo **sí** resultó alcanzable, por una vía distinta de este canal. Se deja la medición y se retira la
  conclusión, en vez de reescribir la viñeta, porque **el canal vacío y el campo inalcanzable eran dos cosas que
  este informe trataba como una sola**, y ése era justamente el error.]*

En la **sala del residente** la cifra sigue siendo **0 / 17** en las dos fotos, y no por falta de mecanismos: la
compuerta de linaje falla en `phase2_digest` porque el núcleo activo `PHASE2_AMENDMENT_8` es `CANDIDATE` y la
compuerta exige un miembro **certificado**. Mientras eso siga así, la cifra de la sala es **estructuralmente**
cero, hagamos lo que hagamos con los mecanismos. Por eso la certificación fue el camino crítico de la noche y no
un trámite.

## 3. Familias

| | ANTES | DESPUÉS |
|---|---|---|
| adaptadores **registrados** | 10 | **11** |
| adaptadores **certificados** | 6 | **6** |

La duodécima familia es `trauma` con shock hemorrágico, y **la eligió la compuerta publicada, no una
preferencia**: de las dos candidatas que quedaban, `trauma` da 3 manejos distinguibles y `renal_colic` da 1, con
un mínimo de 2. Registrar **no** es certificar, y las magnitudes del trauma viven fuera del digesto del núcleo.

Lo que esa familia **estrenó**: el único déficit de volumen de llegada escrito por un autor en todo el banco es
el suyo, y despejando por álgebra la fracción de precarga de referencia del propio núcleo cierra en **700,0 y
800,0 mL exactos**, con ida y vuelta. Es una entrada que el núcleo ya tenía y que nadie había usado.
Lo que **no** estrenó, dicho con la misma claridad: la frecuencia cardíaca de llegada **no es promovible por
declaración** —el banco declara 132 y 126 /min, el núcleo predice 86,10 y 87,58— porque la señal aguda de
déficit al arribo lee entrega de oxígeno y no volumen.

## 4. Intervenciones y dependencias heredadas

| | ANTES | DESPUÉS |
|---|---|---|
| intervenciones que alcanzan el mecanismo del núcleo | 4 / 6 | **4 / 6** |
| mecanismos heredados retirados | 0 / 26 | **0 / 26** |
| cantidades que el núcleo calcula y nada lee | 39 de 42 | **39 de 42** |

**La cifra «4 de 6» es correcta de lo que mide y le faltaba la de al lado.** Se midió que no hay dos caminos
sino **tres**, y que el que la autoridad viva usa no es el del laboratorio:

| puerta | qué es | ¿declara el lector del tono? | cantidades que mueve |
|---|---|:-:|:-:|
| el adaptador **registrado** | la sombra propia de **cada** encuentro; alimenta los registros certificados. **Es la que mide la foto** | no | **0** |
| la copia del **laboratorio** | un perfil que se descarta al terminar | sí | 9 y 8 |
| el adaptador **ligado a las instantáneas** | lo que `FD-AUTHNE` puso en la autoridad viva | sí | **9 y 9** |

Por la tercera puerta, una sola orden de `start 10 mcg/min` al minuto 10 mueve nueve cantidades a 60 minutos:
`sbp` **+13,64**, `map` +10,13, `dbp` +8,37, `hr` −3,13, `crt_s` **+0,27**, `respiratory_rate` +0,13, `lactate`
**+0,036**, y la consciencia de 1 a 0 — **sin ninguna ecuación «fármaco → mmHg»**, por la cadena orden → espejo →
escritor → soporte vasoconstrictor común → tono → presión.

**El hallazgo clínico, que no se buscaba:** la presión **comprada con vasoconstricción** y la **recuperada al
detener el sangrado** llegan casi al mismo número por caminos opuestos, y el núcleo las distingue. La
norepinefrina sube la sistólica 13,64 mmHg y al mismo tiempo **empeora** el relleno capilar (+0,27 s) y **sube**
el lactato (+0,036); la hemostasia sube 12,16 mmHg y **mejora** el relleno (−0,55 s) y **baja** el lactato
(−0,027). **Dos presiones iguales no son el mismo paciente**, y es la misma dirección que ya se había medido en
otra familia.

**Por qué la cifra no se completó, y por qué no es una magnitud:** declarar el lector en el adaptador registrado
**no elegiría ningún número** —la instantánea ratificada y el testigo llevan los mismos cuatro valores, campo por
campo—. Lo que falta es la certificación del linaje (la **única** de las diez condiciones que falla; bajo vista
previa la compuerta abre con cero) y una **decisión de alcance que es docente**: declararlo extendería esa
instantánea de dos casos de la autoridad de desarrollo a **todos** los encuentros de la familia y a los registros
certificados, que es un alcance distinto del que se ratificó en noviembre (`TD-1753`).

**Y la cifra no se puede maquillar, porque el núcleo lo impide en dos sitios**: la norepinefrina del núcleo **no
se construye** sin sus tres magnitudes aprobadas, y la corrida se niega si se escribe el soporte con su lector sin
declarar, diciendo que «nada lo leería». **Representar la orden y declarar el lector son lo mismo en esta
familia**, así que no hay forma de subir la columna sin mover nada.

De la hemostasia se midió algo que la sonda declaraba mal: su cero es correcto, pero no porque una orden no
construya la intervención, sino porque **esa orden no existe** — ni `endoscopy` ni `procedure` están en el
vocabulario del motor. El residente pide una interconsulta, el motor fija el momento por su propio reloj, y ahí
el adaptador registrado **sí** mueve nueve cantidades.

**Ninguna dependencia heredada se retiró, y ahora se sabe que esa cifra NO SE MOVERÁ POR CONSTRUCCIÓN**, que es
un hallazgo distinto de «falta certificar». Se midió que las 26 son **las filas de la matriz de GI** —17 campos más 9
dominios— y que son tres hechos los que las sostienen, no uno:

1. **la autoridad escribe ENCIMA del motor heredado, no lo sustituye**: repone su valor sobre el refresco del motor,
   así que un encuentro sin autoridad sigue viendo el mecanismo heredado entero;
2. los lectores heredados que un encuentro real ejecuta viven en **módulos sellados** que no se tocan;
3. el núcleo **no tiene autoridad sobre ninguna de las 26 filas** —el dominio de la única autoridad viva es
   `sbp`, `dbp` y `map`—.

El primero es el que importa: **mientras la autoridad escriba encima en vez de sustituir, esta cifra seguirá en 0
aunque el linaje se certifique y se concedan filas**. Moverla no es una medición ni una certificación: es una
**decisión docente** sobre si la autoridad sustituye al mecanismo heredado. Hasta hoy el informe decía que bastaba
con abrir la compuerta; eso era incompleto.

**Lo que sí se retiró son dependencias transitorias redundantes, que son otra cosa:** andamiaje que duplicaba lo que
el núcleo ya hace. **Seis**, con la prueba que corresponde a un retiro —no que las pruebas pasen, sino que **ninguna
cifra de paciente se mueva**—: **0 cifras movidas sobre 1 417 hojas comparadas**, las 122 derivadas y los 122 estados
de los dos casos de GI idénticos, y **los digestos de trayectoria sin moverse**, que es justo lo que distingue un
retiro de una enmienda. Tres eran capa contra núcleo (la declaración del bloqueo estructural y la regla del escape) y
tres eran capa contra capa: un módulo nuevo volvió a declarar la magnitud provisional, los testigos y el interruptor
que su predecesor ya declaraba.

Dos cosas que ese trabajo dejó claras y conviene no perder:
- **la comparación no era vacua**: reponer las cuatro magnitudes con otro número mueve 18, 78, 16 y 16 cifras. Y
  construir ese control **destapó un defecto de la propia medición** —reponer sólo el atributo del módulo movía cero
  en dos de los cuatro, porque Python ata el valor por omisión al definir la función—; sin eso el cero habría sido
  cierto por la razón equivocada.
- **faltaba el detector**: de los cinco modos de convertirse en un segundo motor, «recalcular física que el núcleo ya
  calcula» era **el único sin detector**, y por eso entraron las dos copias sin que nada se pusiera rojo. Ahora lo
  mide en cuatro clases, con sus exclusiones declaradas y el agujero residual dicho: una copia **renombrada** no la
  ve.

**Demostrado retirable y NO retirado:** la vía estructural entera de la capa de bradicardia, con tres bloqueos
comprobados —la etapa sigue `CANDIDATE`, la regla sigue sin declarar, y **ninguna persona docente ha revisado a los
cuatro pacientes completos**—.

## 5. Lo que sí avanzó, y que no es una cifra de observable

- **Tres defectos reales reparados en la fuente**, no en la prueba: un filtro de barrido que se auto-excluía y
  devolvía cero importadores donde hay trece; una función de traducción sin importar en `app.py`, que un cambio
  de 34 sitios en 13 módulos dejó sólo ahí; y un conversor de cantidades que no conocía tres prefijos y afectaba
  a `respiratory_support`.
- **Una negativa de seguridad que se estaba destruyendo en silencio:** la corrida en sombra pasaba un argumento
  nulo al núcleo, que moría seis cuadros más abajo con un error genérico y se tragaba la causa declarada. Ahora
  levanta una excepción que nombra familia, caso y motivo. Comprobado que **no afloja**: la corrida sigue sin
  ocurrir.
- **Una guarda que yo mismo violé.** Una línea había prohibido barrer el árbol con enumeración cruda, y mi propia
  integración del censo de colisiones añadió exactamente eso: tres barridos, cada uno con su filtro a mano. El
  defecto estaba **vivo**, no era teórico —1 605 archivos contra 1 595—. Reparado haciendo pasar los tres por el
  enumerador único, con la equivalencia comprobada archivo por archivo antes de tocar.

## 6. Las tres correcciones de criterio que valen más que una cifra

1. **«Verde en las dos direcciones» es imposible para la vía del tono**, y exigirlo era un error mío: sin vista
   previa esa compuerta se niega a abrir **por diseño**, porque el núcleo activo no está certificado. La
   verificación correcta ahí es **«idéntico al árbol base»**.
2. **Hay tres estados, no dos: pasado, fallado y saltado.** Al menos cuatro pruebas se **saltan** sin vista
   previa declarándose estado de una enmienda en certificación. Ver verde sin vista previa no basta.
3. **Los controles negativos son 13, no 10.** Mi lista estaba mal en tres, y se la venía pasando a cada línea
   como «no tocar», lo que **escudaba dos defectos reales**. Tres volvieron a ser controles al repararles el pin.

## 7. Lo que sigue necesitando una persona

Ninguna de estas es técnica, y por eso ninguna se tomó:

- **`GI-D3`** — si GI declara el tripleto ácido-base. Movería exactamente tres observables; copiar el número de
  otra familia sería elegir una magnitud clínica.
- **La bradicardia** (la más urgente de las previas) — si los tres casos declaran reserva cronotrópica o bloqueo
  farmacológico.
- **`FD-A8-01`** — la fila no existe en el Decision File y la citan las tres piezas de la octava re-ligación.
- **`C-D32`, `C-D33`, `C-D34`** — dónde cae un arribo hipovolémico de trauma en la curva de precarga (tres
  testigos, ninguno elegido, ~95 mmHg de separación), el agua pulmonar del hemotórax sin escritor, y si un arribo
  sin tratar debe detener la corrida.
- **`TD-888`, `TD-1053`, `C-D9`**, la severidad de llegada de los dos casos de GI, y el sucesor del registro
  sellado del opioide.

## 8. Lo que este informe NO dice

- **No dice que la Enmienda 8 esté certificada.** Es `CANDIDATE`, y mientras lo sea la compuerta no abre.
- **No dice que ningún observable haya llegado a la sala.** Sigue en 0 / 17 y la razón es estructural.
- **No cuenta las pruebas reparadas como fisiología integrada.** Son dos cosas distintas y el mandato lo exige.
- **No registra ninguna revisión humana.** Ninguna de las trayectorias nuevas la ha visto una persona docente.
- **No mide el 17/17 como alcanzable hoy:** el techo sin elegir una magnitud clínica es 12 de 17, y los tres del
  ácido-base esperan a `GI-D3`.

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El piloto con residentes sigue **pospuesto**. `demo-estable`
intacta en `b3c9c58a`, comprobada después de cada publicación.
