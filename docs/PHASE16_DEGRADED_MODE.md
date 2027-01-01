# Fase 16 · El modo degradado de la sustitución: los tres estados, declarados y comprobados · `TD-2851`

**Qué es esto.** El cierre de un **silencio**, no una integración. `docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.2 midió, con
cuatro rompedores sobre encuentros reales, que la capa de sustitución efectiva de la presión de GI **no tenía modo
degradado** y que sus dos modos de fallo **no se decían en ninguna parte**. Esta etapa hace los tres estados
**observables y comprobables**: la capa declara en cada turno cuál está en curso, la procedencia del turno lo lleva, y
un campo congelado deja de atribuirse al motor heredado. El método y los rompedores se **reutilizan**; no se escribió
ninguno nuevo.

**Qué NO es, y es tan importante.** El apartado 33 del mandato dice que «mostrar etiquetas sin gobernar su fuente» no
cuenta como integración fisiológica. Esta etapa **ni siquiera muestra una etiqueta**: el estado viaja en el registro y
en la procedencia, y **no cambia lo que ve el residente**. Y sobre todo: **no decide qué debe pasar** cuando la
autoridad se detiene o el núcleo calla —si el encuentro se detiene, si el residente ve un aviso, si hay retroceso
declarado al motor heredado—. Eso toca qué significa una detención para un encuentro y es **decisión docente**; queda
abierta, con la medición al lado (§7). No amplía ninguna autoridad, no elige ninguna magnitud, constante ni regla
clínica, y no toca `clinical_core/`, el lector congelado (`family_parser.py`, `active_order_context.py`),
`family_engine.py`, `clinical_cases.py`, `validation/`, los baselines ni ningún registro sellado anterior.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; ninguna bandera, concesión ni instantánea se movió. **Ninguna persona
docente ha revisado nada de esto y no es una validación clínica ni educativa.**

---

## 1 · Los tres estados, más los tres que no son una degradación

Son constantes explícitas de `substitution_site` (§ 2.1 de su fuente), y la capa **deriva** cuál está en curso de la
evidencia del turno: el veredicto de cierre, el reloj al abrir y al cerrar, y si la autoridad escribió un candidato,
leído de su propio registro. Ninguno se declara a mano.

| constante | qué dice | ¿degradado? |
|---|---|---|
| `GOVERNING` | la autoridad comprometió el dominio en este turno: el valor es el que ella escribió | no |
| `STOPPED` | la autoridad **se detuvo** *[2027-01-01, punto 7 del mandato de continuidad nocturna: el usuario resolvió `TD-3004`. Este renglón describía lo medido entonces, que es lo que el mandato ahora **prohíbe**: «Prohíbo regresar silenciosamente al motor heredado». Hoy, donde la autoridad gobernó, su estado **se conserva** y la evolución experimental del dominio queda **en pausa**; donde no llegó a gobernar, el estado es `NEVER_GOVERNED` y no se pausa nada. Ver `docs/PHASE17_DEGRADED_SEMANTICS.md`]* | **sí** |
| `NEVER_GOVERNED` | *[2027-01-01, punto 7]* la autoridad se detuvo **sin gobernar ningún minuto**: no hay estado experimental que conservar, y el motor heredado calcula el dominio desde el primer minuto, **declarado aquí** | **sí** |
| `NO_CORE_VALUE` | el núcleo **no produjo valor** para este minuto y la capa siguió rechazando la escritura heredada: el campo no es una medición de este minuto | **sí** |
| `NO_MINUTE_DUE` | ningún minuto simulado pasó en este turno, así que no había valor que producir | no |
| `NOT_INSTALLED_STATE` | la capa no está instalada en este encuentro (la bandera no nombra un modo) | no |
| `LEGACY_LEAKED` | el dominio cambió dentro del turno sin venir de la autoridad; el veredicto ya lo acusa y el estado no lo suaviza | — |

### 1.1 · Por qué el reloj es necesario y no un adorno

`CARRIED_FROM_THE_START_OF_THE_TURN` es un veredicto **admisible**: un turno que no mueve el reloj —una vía venosa—
cierra con el dominio valiendo lo que valía, y eso es correcto. El núcleo mudo cierra con el **mismo** veredicto, y ahí
no es correcto: el tiempo pasó y nadie produjo un número. Sin el reloj los dos son indistinguibles, que es exactamente
el silencio que `TD-2851` midió. Por eso el turno anota `sim_time` al abrir y al cerrar, y el estado se deriva de la
diferencia. Medido: en el brazo del núcleo mudo, **9 de 10** turnos declaran `NO_CORE_VALUE` y **1** —`iv_line`, el
único que no mueve el reloj— declara `NO_MINUTE_DUE`.

---

## 2 · El control negativo, obligatorio y en las dos direcciones

Cinco brazos sobre `gi_bleed_57m`, con el recorrido de diez turnos de la etapa anterior y los rompedores que ya
existían. Una **sola** función (`problems_of`) contesta por los cinco, a propósito: el control negativo del
instrumento pasa por ella, y si la comprobación viviera repartida en asertos el control probaría otra cosa que la
prueba.

| brazo | qué rompe | estados declarados | turnos degradados |
|---|---|---|---|
| la autoridad sana | nada: es el control | `GOVERNING` **10 / 10** | **0** |
| la autoridad se detiene | el centinela de `pulse_present`, que la autoridad **lee** | `NO_CORE_VALUE` ×1, luego `NEVER_GOVERNED` **9 de 10** *[2027-01-01, punto 7: eran `STOPPED`. La propia prueba de este brazo ya medía `committed == []`: la autoridad no comprometió ningún minuto, así que no hay nada que pausar]* | 10 |
| se detiene **después** de gobernar | ningún rompedor: la orden que esta configuración no soporta (`TD-2852`) | `GOVERNING` ×2 y el encuentro **termina** (§6.1) | 0 |
| el núcleo calla | `AuthoritySite.minute` devuelve `None` | `NO_CORE_VALUE` **9 de 10**, `NO_MINUTE_DUE` ×1 | 9 |
| la capa apagada | nada: la bandera no nombra ningún modo | ninguno (no hay informe de turno) **0 / 10** | **0** |

**Con la autoridad sana el estado es «gobierna» en todos sus minutos y ningún minuto se declara degradado. Con cada
rompedor puesto el estado cambia y nombra su razón.** Las dos direcciones, medidas.

### 2.1 · Un lector falso tiene que reventar la prueba, y revienta

Dos falsificaciones de la **lectura** sobre la medición real —no del encuentro: los minutos, el reloj y la presión son
los mismos, y se comprueba—:

* **un lector que siempre dice «gobierna»**: `problems_of` sale con problemas y nombra los brazos que rompe —el del
  centinela y el del núcleo mudo—. No rompe el brazo sano, porque ése ya dice «gobierna», y eso es correcto;
* **un lector mudo**, que es el silencio de antes de `TD-2851`: también sale con problemas. Un turno sin estado **no**
  se lee como «gobierna»: `physiology_view.turn_governance_state` de un informe sin el campo contesta «no lo dice».

---

## 3 · El modo (a): la autoridad se detiene

Con `pulse_present = False` la autoridad se detiene con `VALIDATION_REFUSED: ['no_legacy_arrest']` **dentro del primer
turno**, y no compromete ningún minuto. Lo que pasa después, medido turno a turno:

* el **primer** turno declara `NO_CORE_VALUE`: la capa seguía instalada, la validación del minuto se refusó y nadie
  produjo un número para él;
* los **9** siguientes declaran `NEVER_GOVERNED` *[2027-01-01, punto 7]*, con la razón de la autoridad dentro del propio estado, y la propiedad del
  dominio ya no se afirma en ninguno;
* el encuentro **no se detiene**: la presión que el residente lee al final es **104/63** en vez de **114/70**, y nada en
  la pantalla dice que el motor cambió. Eso **sigue igual**: esta etapa no lo repara, lo hace legible.

### 3.1 · Un hallazgo sobre la cifra publicada: «138 → 60» era el mismo informe contado diez veces

`TD-2851` publica que «las escrituras rechazadas caen de **138** a **60**». Medido aquí, con el árbol base y antes de
esta etapa: cuando la autoridad se detiene, `resolve` deja de conceder el dominio, `authority_turn` devolvía el turno
de siempre y `substitution_site.publish` **no corría**. La página conservaba entonces el informe del último turno en
el que la capa **sí** estaba instalada, y los diez turnos del brazo leían ese mismo informe: los diez decían
`legacy_writes_refused = 6` y los diez decían que el dominio estaba **en propiedad**. El **60** es `6 × 10`, no sesenta
rechazos repartidos.

Era, además, **peor que un silencio**: el registro del turno afirmaba una propiedad que ya no existía. Reparado aquí y
medido: un turno en el que la capa no se instala porque la autoridad se **detuvo** se publica ahora, de modo que la
serie por turno es `[6, 0, 0, 0, 0, 0, 0, 0, 0, 0]`, el total es **6** y la propiedad sólo se afirma mientras la capa
está instalada.

### 3.2 · «Dejó de gobernar en el minuto N» es legible, y de dónde sale

Sin guardar ningún estado nuevo: del **ancla de procedencia durable** que un compromiso real de la autoridad deja en el
propio estado, leída por clave igual que la lee `physiology_view`. El estado `STOPPED` nombra el último minuto que la
autoridad gobernó, o dice que el encuentro **no llegó a tener ninguno** —que es el caso del brazo del centinela— y por
tanto que el dominio lo gobierna el motor heredado desde el principio. Las dos detenciones se distinguen, y se
comprueba con un ancla que escribe el **escritor real** (`runtime_authority_session.advance_anchor`) sobre el punto y
el minuto que la medición de la página dejó.

---

## 4 · El modo (b): el núcleo calla, y el campo congelado deja de leerse como un paciente estable

Con `AuthoritySite.minute` devolviendo `None` la capa **no** deja de rechazar —las mismas **138** escrituras heredadas
se siguen rechazando, exactamente como con la autoridad sana— y el dominio se queda en **88/54/65**, el valor con el
que el paciente llegó, durante todo el encuentro. El encuentro recorre los mismos minutos y no se detiene.

Lo que cambia aquí es **el registro**:

* los **9** turnos en los que pasó al menos un minuto declaran `NO_CORE_VALUE` y **nombran los campos** que nadie
  produjo: `dbp`, `map` y `sbp`;
* la procedencia de cada uno de esos campos contesta `NO_ENGINE_PRODUCED_THIS_VALUE_IN_THIS_MINUTE_IT_IS_THE_VALUE_THE_FIELD_CARRIED`
  y **ya no** `THE_VALUE_IN_THE_STATE_WAS_WRITTEN_BY_THE_LEGACY_FAMILY_ENGINE`, que era falso: la capa rechazó esa
  escritura. No es un tercer motor; es la ausencia de los dos.

El veredicto cambia **sólo** ahí. Con la autoridad sana, con la capa apagada y en el turno que no mueve el reloj la
vista contesta exactamente lo que contestaba, y se mide campo por campo. Y en el estado `STOPPED` el valor **sí** lo
produjo el motor heredado, así que la marca no se reparte de más: se comprueba que ningún campo la lleva ahí.

---

## 5 · La ruta de producción, que esta etapa no puede cambiar

Publicar la procedencia de un turno degradado no puede convertirse en una escritura por turno en producción. Medido en
las dos direcciones:

* con la bandera de la capa **apagada**, `runtime_authority.authority_turn` devuelve **el objeto que siempre
  devolvió** —no lo envuelve—, no se publica nada en el almacén, y el estado declarado es `NOT_INSTALLED_STATE` con
  razón `THE_SUBSTITUTION_FLAG_IS_NOT_SET_TO_A_MODE`;
* `degraded_turn` corta en la bandera **antes** de consultar el almacén: con un almacén que revienta al consultarlo, un
  turno sin capa se resuelve igual. Una consulta del entorno y un atributo, que es lo que costaba;
* en un encuentro real con la bandera apagada no hay informe de turno en absoluto: **0 / 10** turnos declaran estado y
  ninguno afirma propiedad.

---

## 6 · Los límites, medidos y dichos

### 6.1 · Una premisa que la medición desmintió: la detención **después** de gobernar no es alcanzable por la página

El encargo pedía poder distinguir «el núcleo dejó de gobernar en el minuto 23 y lo que ves desde ahí es del heredado».
Medido: la única detención posterior a un compromiso real que esta configuración permite —la orden de norepinefrina,
que `TD-2852` ya midió como acción no soportada— **termina el encuentro**: la página deja de ofrecer el área de texto
de las órdenes y el turno siguiente ni siquiera ocurre. Los dos turnos que sí ocurren declaran `GOVERNING`, y el
último nombra el minuto **2** como el minuto que la autoridad gobernó. De modo que, hoy, **`STOPPED` con un minuto
gobernado detrás no ocurre en un encuentro**: o la autoridad se detiene antes de su primer compromiso y el encuentro
sigue, o se detiene después y el encuentro acaba. La rama que nombra el minuto se ejercita con el ancla que el
escritor real produce (§3.2), **y eso no es un encuentro**: se dice en vez de fabricarse.

### 6.2 · Los demás límites

* La marca de «no lo produjo nadie» cubre **sólo** los turnos en los que pasó al menos un minuto. En un turno sin
  avance el valor tampoco lo produjo nadie, pero no había valor que producir, y ahí la vista sigue contestando lo que
  contestaba. Declarado, no escondido.
* **Un** dominio con autoridad viva —la presión de GI— y **dos** casos, los que la concesión nombra. Un recorrido de
  diez turnos; otro daría otros números, y lo que no cambiaría es el patrón de estados, que **replica** en el segundo
  caso: mismos estados turno a turno, y el campo congelado es el de **su** paciente y no el del primero.
* El estado se declara **al cerrar** el turno, que es cuando la evidencia existe. Un lector que pregunte a mitad de
  turno no la tiene.
* `NO_CORE_VALUE` no dice **por qué** el núcleo no produjo valor: dice que no lo produjo. La razón de la autoridad
  viaja en el estado `STOPPED`, que es donde la autoridad la deja.
* El coste: **diez** encuentros reales por las pantallas de Streamlit, unos cuatro minutos.
* **Ninguna persona docente ha revisado nada de esto y no es una validación clínica ni educativa.**

---

## 7 · Lo que queda como decisión docente, con su medición al lado

Esta etapa **no decide qué debe pasar**. Lo que la decisión necesita tener delante, medido:

| pregunta abierta | lo que hoy pasa, medido |
|---|---|
| ¿debe detenerse el encuentro cuando la autoridad se detiene? | hoy **no** se detiene: recorre los diez turnos y la presión final pasa de 114/70 a **104/63** |
| ¿debe verlo el residente? | hoy **no** ve nada: ninguna pantalla de ningún brazo nombra el estado, y esta etapa no añade ninguna etiqueta |
| ¿debe haber un retroceso **declarado** al motor heredado? | hoy el retroceso ocurre **de hecho** —la capa desaparece y el motor heredado vuelve a gobernar el dominio— y ahora queda **declarado en el registro**, que no es lo mismo que decidido |
| ¿qué debe pasar cuando el núcleo no produce valor? | hoy el campo se **congela** en el valor de la llegada durante 45 minutos, el encuentro no se detiene, y el registro dice que nadie lo produjo |
| ¿qué significa una detención para un encuentro? | sin decidir; es la decisión de la que dependen las cuatro anteriores |

Ninguna de estas cifras decide nada: dicen qué pasa hoy para que la decisión se tome sobre evidencia y no sobre una
descripción.

---

## 8 · Qué cuenta y qué no, contra el apartado 33

| lo que el apartado 33 prohíbe contabilizar | ¿esta etapa lo hizo? |
|---|---|
| aumentar el número de pruebas | no como logro: las pruebas son el instrumento de la medición, no su resultado |
| reparar el ejecutor | no se tocó |
| regenerar documentos | sólo los derivados que el registro de deuda obliga a regenerar al crecer |
| registrar adaptadores | **ninguno** |
| calcular cantidades que nadie lee | ninguna: el estado lo lee la procedencia del turno, que es una vía que ya existía |
| **mostrar etiquetas sin gobernar su fuente** | **ninguna etiqueta**: nada nuevo en pantalla. Lo que esta etapa cierra es un silencio del **registro** |
| sobrescribir resultados del heredado | ninguna sobrescritura nueva; se declara dónde la sustitución **deja** de sostenerse |
| retirar dependencias transitorias que no sustituyen fisiología | ninguna se retiró |

**Las cifras de progreso no se movieron.** `0 de 26` mecanismos heredados sustituidos y `0 / 17` efectivos en la sala
siguen donde estaban: esta etapa **no integró nada**. Lo que aporta es que los dos modos de fallo de la única
sustitución que existe hoy **se pueden leer**, y que uno de ellos afirmaba en el registro una propiedad que ya no
tenía.

---

## 9 · Dónde está la evidencia

* Las primitivas de medición: `test_degraded_mode_analysis.py` (sólo lectura), que **reutiliza** los rompedores de
  `test_engine_attribution_analysis.py`.
* Las pruebas: `test_degraded_mode.py`, en once familias: A el instrumento, B el control negativo en las dos
  direcciones, C que un lector falso revienta, D el modo (a), E el modo (b), F la procedencia, G la ruta de
  producción, H la pantalla, I los límites —incluido el que la medición desmintió—, J la replicación en el segundo
  caso y K que cada cifra de cabecera de este documento sea la que salió de la medición.
* La capa: `substitution_site/__init__.py` §2.1, y el cruce declarado que publica la procedencia de un turno
  degradado, `runtime_authority.authority_turn`.
* La lectura: `physiology_view.turn_governance_state` y `physiology_view.governance_of`.
* La etapa que midió el silencio: `docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.2 y `TD-2851`.
* Cómo reproducirlo:

```bash
python3.11 -m pytest -q -p no:cacheprovider test_degraded_mode.py
```

**Estado:** `PHASE16_DEGRADED_MODE_DECLARED_AND_MEASURED_DEVELOPMENT_ONLY_NO_CLINICAL_VALIDATION`.
