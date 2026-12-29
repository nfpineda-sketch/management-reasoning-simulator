# Capacidad, oportunidad, evidencia, interpretación y evaluación

**Decisión que lo autoriza:** punto 6 del mandato del 2026-12-29 — «**no acepto que la posibilidad de ejercitar una
competencia dependa exclusivamente de que cambie un observable fisiológico** … **No fuerces una puntuación mayor.
Mejora la validez de la representación.**»

## 1. El error que esto corrige, y no era de grado

El puente publicado el mismo día decidía que una competencia se puede ejercitar si **algún observable que necesita
se mueve**. De las ocho formas de demostrar razonamiento que el mandato nombra:

- **cinco no necesitan** que ningún observable se mueva;
- y en **tres** un observable en movimiento **contradice o destruye** la oportunidad.

| forma | qué necesita del paciente | ¿un observable en movimiento? |
|---|---|---|
| anticipar complicaciones | nada todavía: ocurre antes de la respuesta | no es necesario |
| **prevenir el deterioro** | que el deterioro **no** ocurra | **lo contradice** |
| seleccionar y priorizar | que haya más de una intervención razonable | no es necesario |
| **reconocer estabilidad** | que el paciente esté estable y siga estándolo | **lo destruye** |
| **interpretar la ausencia de respuesta** | que la intervención **no** cambie nada | **lo contradice** |
| decidir no intervenir | que no intervenir sea defendible | no es necesario, y puede sobrar |
| planificar la reevaluación | nada: es del residente | no es necesario |
| adaptarse a información nueva | que llegue información, que puede ser un laboratorio | no es necesario |

Así que `asthma` 0/11 y `opioid` 0/11 medían algo distinto de lo que decían medir, y corregirlo **no es subir la
puntuación**: es dejar de usar un criterio que para la mitad de las formas apunta al revés. El puente **no se
borra, se acota** a las formas que sí dependen de que algo se mueva.

## 2. Por qué dieron cero, con las tres causas separadas

| familia | ¿límite fisiológico? | ¿diseño del caso? | ¿definición demasiado restrictiva? |
|---|:-:|:-:|:-:|
| `asthma` | **sí** | no | **sí** |
| `opioid` | no | no | **sí** |

**Las dos cosas son ciertas a la vez en el asma y no se sustituyen:** hay un límite fisiológico real y medido — su
único escritor mueve `aux.mechanics_efficiency` y ningún observable la lee (`TD-600`) — **y** el criterio era
demasiado estrecho. Decir sólo uno de los dos engañaría.

En el opioide **no hay límite fisiológico**: su escritor mueve la frecuencia respiratoria, que es justo el signo
que la naloxona corrige. El caso ofrece anticipación, decisión de no intervenir prematuramente y planificación de
la reevaluación, y nada de eso exigía un segundo observable.

## 3. Las cinco capas

| capa | qué contesta | cómo se obtiene |
|---|---|---|
| 1 · **capacidad fisiológica** | qué puede representar el simulador | corriendo el motor: qué escribe cada mecanismo y qué observable se mueve |
| 2 · **oportunidad educativa** | qué situación le plantea **este** caso | **no se deduce de la capacidad**: un caso puede ofrecer una decisión de no intervenir sin que nada se mueva |
| 3 · **evidencia registrada** | qué hizo y dijo el residente | el Management Trace, con el origen que el encuentro registró; **nunca se infiere** |
| 4 · **interpretación del razonamiento** | qué se puede leer de esa evidencia | devuelve evidencia y clases de limitación, **nunca un juicio ni un puntaje** |
| 5 · **evaluación docente** | el juicio | lo hace una persona. **La IA nunca asigna**, y no hay puntaje global ni ranking |

La capa 2 es la que faltaba, y es donde vivía la confusión: tratar la capacidad fisiológica como si fuera la
oportunidad educativa.

## 4. Lo que esto NO hace

- no declara ninguna oportunidad ni la registra en el banco;
- **no sube ninguna puntuación**: cambia el criterio, que estaba midiendo otra cosa;
- no juzga a ningún residente: la quinta capa es de la persona docente;
- no dice que un caso **ofrezca** una forma, sólo que la fisiología no la excluye — que la ofrezca de verdad sigue
  siendo una decisión docente sobre el diseño de ese caso;
- no sustituye al puente de observables: lo acota a las formas que sí dependen de uno.
