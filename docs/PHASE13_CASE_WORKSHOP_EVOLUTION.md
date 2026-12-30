# Fase 13 · El taller de casos prueba la evolución de la enfermedad y las alternativas de manejo

**Fecha:** 2026-12-30 · **Capa:** `phase5_families/draft_evolution.py` (sólo desarrollo)

El cuarto verbo del taller probaba el **arribo**: que el borrador se anclara y que el núcleo lo integrara. Eso deja una corrida **plana** como resultado correcto --sin escritores de enfermedad nada debe moverse-- y, por lo mismo, **no distingue un manejo de otro**: dos alternativas razonables le salen idénticas. El quinto verbo corre la enfermedad y cada alternativa, y devuelve la comparación.

## 1 · Los puntos de extensión, y de dónde sale cada magnitud

| punto | qué construye | qué lee | de dónde salen sus magnitudes |
|---|---|---|---|
| `arrival` | los anclajes del arribo | los quince valores autorizados del caso | la regla certificada del arribo |
| `disease` | los escritores de la enfermedad | el nombre de la sonda de familia que el borrador declara | clinical_core.bands.PROBES, verbatim y declaradas SINTÉTICAS por el propio núcleo |
| `management` | los escritores comunes de la intervención | qué, cuándo y cuánto declara cada paso de la alternativa | la decisión clínica, del paso; los parámetros fisiológicos, de clinical_core.blood_anchors.REFERENCE (PROVISIONAL, no aprobada) |
| `source_control` | el control definitivo de la fuente | el minuto en que la alternativa lo consigue | ninguna: un procedimiento se completa en un minuto y no lleva constante |

**Ninguna magnitud fisiológica se elige aquí**: la de la enfermedad es la sonda sintética que el núcleo ya declara, y la de los escritores de manejo es la tabla provisional del propio núcleo. La alternativa declara la decisión clínica. Los mecanismos de enfermedad disponibles son los **5** que el propio núcleo declara (`bronchospasm`, `haemorrhage`, `opioid`, `vasodilation`, `vasodilation_with_demand`), reusados **verbatim** salvo el identificador, y el núcleo dice de sus magnitudes que son sintéticas.

## 2 · Primera familia: `opioid`, mecanismo `opioid`, 60 minutos

| alternativa | ¿cambió el curso? | lecturas que separan (algún minuto) | ¿sigue al final? | pasos sin construir |
|---|---|---|---|---|
| oxígeno temprano | sí | `spo2` | `spo2` | 0 |
| oxígeno tardío | sí | `spo2` | `spo2` | 0 |
| volumen sin oxígeno | sí | `crt_s`, `dbp`, `map`, `sbp` | `crt_s`, `dbp`, `map`, `sbp` | 0 |
| incompleta: oxígeno sin minuto | no | ninguna | ninguna | 1 |

**Hallazgo.** «oxígeno temprano» y «oxígeno tardío»: dos manejos distintos recorren cursos distintos y dejan al paciente IGUAL al final: la diferencia es transitoria, y un caso que sólo se lea al cierre no la mostraría.

Es lo que un caso leído **sólo al cierre** no mostraría, y por eso la comparación separa las dos preguntas: si el manejo cambió el curso, y si la diferencia sigue estando al final.

**Un paso incompleto no se rellena.** «incompleta: oxígeno sin minuto»: el paso no declara at_minute, y no se rellena. No cambia el curso, y eso **no** es empeorarlo: es que no se ejecutó nada.

## 3 · Segunda familia: `pneumonia` (`pneumonia_46f`), mecanismo `vasodilation`

Lo que hace reutilizable a un punto de extensión no es que exista, sino que otra familia lo use con otras clases de manejo. Aquí se ejercitan las tres que escriben volumen, sangre y oxígeno:

| alternativa | ¿cambió el curso? | lecturas que separan (algún minuto) | ¿sigue al final? | pasos sin construir |
|---|---|---|---|---|
| cristaloide | sí | `consciousness_level`, `crt_s`, `dbp`, `map`, `pulse_rate_bpm`, `sbp` | `consciousness_level`, `crt_s`, `dbp`, `map`, `pulse_rate_bpm`, `sbp` | 0 |
| glóbulos rojos | sí | `consciousness_level`, `crt_s`, `dbp`, `map`, `pulse_rate_bpm`, `sbp` | `consciousness_level`, `crt_s`, `dbp`, `map`, `pulse_rate_bpm`, `sbp` | 0 |
| oxígeno | sí | `pulse_rate_bpm`, `spo2` | `pulse_rate_bpm`, `spo2` | 0 |

Las tres cambian el curso y **ninguna** da el mismo curso que otra (`the_alternatives_are_distinguishable == True`). El oxígeno y el volumen separan lecturas **distintas**, y aquí la consciencia común sí se mueve, cosa que en la familia del opioide no pasaba.

## 4 · Lo que el quinto verbo no hace

* **Nada entra en el banco.** ni el borrador ni ninguna de sus alternativas entra en el banco oficial: esto corre sobre el esqueleto y no lo inscribe
* **Una corrida no valida.** correr una alternativa no valida clínicamente el caso, no aprueba ninguna magnitud y no lo autoriza con residentes: dice que el borrador responde a un manejo y en qué dirección.
* **Sin lector no corre nada, y lo dice.** La aplicación no importa el núcleo: en la pantalla real el taller declara que la fisiología no es alcanzable desde ahí, y es un arnés de desarrollo el que le entrega el lector.
* **Ninguna alternativa está revisada.** Las de este informe las declara el arnés para ejercitar el mecanismo de comparación; cuáles son los manejos razonables de un caso es una decisión docente.

---

**Lo que este documento no es.** Ni una validación clínica, ni una aprobación educativa, ni una calibración, ni un parámetro aprobado, ni una autorización de uso con residentes. Ningún borrador ni ninguna de sus alternativas entra en el banco oficial, y ningún estado del taller habilita nada. Las alternativas de este informe las declara el arnés de desarrollo: **ninguna persona docente las ha revisado**.
