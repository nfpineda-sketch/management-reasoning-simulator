# E4 · Informe ejecutivo de las decisiones clínicas

**Fecha:** 2026-12-19 · **Decisiones:** FD-E4-21 a FD-E4-30 · **Análisis completo:**
`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` · **Paquete original de las seis:** `docs/PHASE3_GI_E4_DECISION_PACKAGE.md`.

> Un solo informe, para que no tengas que leer las veinte trayectorias una por una. Cada decisión lleva
> recomendación, fundamento, alternativas y **qué le pasa al paciente simulado** si se toma. Al final, lo que
> **realmente** necesita tu intervención y lo que no.
>
> **Corrección respecto del informe anterior.** Dos mediciones nuevas cambian dos recomendaciones: la de **D1** (era
> «cara, exige Fase 2»; es **una declaración**) y la naturaleza de **D0** (era «una decisión de diseño»; es una
> **migración sin terminar**). Están en §1.

---

## 1. Las dos mediciones que cambian el cuadro

### 1.1 La hemorragia digestiva es la **única** familia del simulador sin severidad de llegada

Medido sobre las anclas vivas de las siete familias:

| Familia · caso | deuda de llegada | exceso de lactato aclarable | razón de entrega | frecuencia intrínseca |
|---|---|---|---|---|
| ACS · 70f tronco común | **20** | **2,1** | **0,34** | **80** |
| Embolia pulmonar · 61m | **20** | **3,8** | **0,34** | **80** |
| Embolia pulmonar · 33f | 0 | **1,0** | 1 | **80** |
| Edema pulmonar · 58m | 0 | **1,8** | 1 | **80** |
| Asma · 49m / 24f | 0 | **1,6 / 1,1** | 1 | **80** |
| Opioide · 35m / 67f | 0 | **1,6 / 1,2** | 1 | **68 / 62** |
| **Hemorragia digestiva · 57m y 72f** | **0** | **0** | **1** | **sin declarar** |

Los dos casos de GI son **los únicos** sin exceso de lactato aclarable y **los únicos** sin frecuencia intrínseca. En
todas las demás familias la frecuencia de llegada se descompone en intrínseca + impulso —y por eso tiene camino de
vuelta—, y el lactato de llegada tiene una parte que puede aclarar. **D0 no es una decisión de diseño nueva: es la
única familia a la que le falta lo que las otras seis ya declaran**, y ACS y la embolia son el precedente de cómo.

### 1.2 Lo que bloquea la frecuencia cardíaca es **la banda**, no la ganancia

La frecuencia que el núcleo lee al minuto 0 depende **sólo** de la intrínseca y de la deuda de llegada: la ganancia
del déficit agudo vale cero en este perfil, así que la razón de entrega no aporta nada en el minuto 0 (medido: 84,2 /
104,2 / 112,4 son idénticas con razón 0,85, 0,6, 0,5, 0,4 y 0,34). Y las cinéticas comprometidas repagan la deuda con
τ = 120 min a ganancia 2, cuyo **techo alcanzable es 240**. La banda declarada de la familia se detiene en **60**, y su
propio texto dice que la derivó de un repago de 60 min y que **poner un límite de alcanzabilidad es una decisión
docente**. Es decir: la banda y el perfil **ya no concuerdan**.

Dentro de las cinéticas comprometidas, las dos frecuencias de llegada **sí** se reproducen:

| Caso | deuda de llegada | intrínseca | FC de llegada que lee el núcleo | diferencia con lo autorizado |
|---|---|---|---|---|
| 57 años, varón | **120** | 100 | **124,1** | **+0,1** |
| 72 años, mujer | **60** | 100 | **112,4** | **+0,4** |

El orden de severidad que exige `clinical_core.arrival_severity` se cumple (120 > 60) y **sólo el valor del varón sale
de la banda declarada**; el de la mujer **ya está dentro**. Cerrar D1 es, por tanto, **una declaración contra las
cinéticas comprometidas**, no una recertificación de la Fase 2.

### 1.3 Y con esa declaración, todo se comporta

Medido, curso tratado (1 L + 2 U) frente a curso sin tratar, a las dos horas, con el sangrado **no controlado** en
ambos:

| | 57 años: tratado | 57 años: sin tratar | 72 años: tratado | 72 años: sin tratar |
|---|---|---|---|---|
| FC | 124 → **108** (−16) | 124 → **135** (+11) | 112 → **102** (−10) | 112 → **125** (+12) |
| FR | 26 → 36,5 | 26 → 38,8 | 24 → 33,4 | 24 → 39,6 |
| Lactato | 4,4 → **7,8** | 4,4 → **10,6** | 3,4 → **4,9** | 3,4 → **6,8** |
| Relleno | 5,0 → **4,55** | 5,0 → **5,38** | 4,0 → **3,55** | 4,0 → **4,38** |

Las cuatro separan tratamiento de no tratamiento, en la dirección correcta, **sin tocar una sola ganancia**. Y la
comprobación independiente: el motor heredado muestra en el mismo camino 124 → 109 tratado y → 133 sin tratar; el
núcleo declarado da −16 y +11 frente a los −15 y +9 de la sala. **Coinciden en la frecuencia cardíaca a un par de
latidos**, por caminos distintos.

---

## 2. Las decisiones, una por una

### D0 · Severidad de llegada de los dos casos *(la que importa)*

| | |
|---|---|
| **Recomendación** | **Declararla**, caso por caso, con la deuda de llegada, la frecuencia intrínseca, la razón de entrega y el exceso de lactato aclarable. |
| **Fundamento** | Es la única familia sin ella (§1.1); el andamiaje existe y está certificado; las magnitudes se **derivan** de reproducir la llegada autorizada, no se eligen; y con ella los cinco hallazgos se comportan (§1.3). |
| **Alternativas** | (a) declararla; (b) dejarla sin declarar y declarar la limitación; (c) abrir una Enmienda con un mecanismo nuevo — **innecesaria**. |
| **Consecuencia sobre el paciente simulado** | El residente que reanima bien **ve bajar la frecuencia y el lactato**; el que no reanima los ve subir. Hoy no ve moverse ninguno de los dos. Afecta a **20/20**. |
| **Qué necesito de ti** | **Juicio clínico:** si estos dos pacientes llegan **tan enfermos** como dicen esos números (deuda 120 y 60, intrínseca 100, entrega 0,85). No es una magnitud suelta: es cuán descompensado llega cada uno. |

### D1 · Frecuencia cardíaca

| | |
|---|---|
| **Recomendación** | **No reabrir la ganancia cronotrópica.** Ampliar la banda de deuda de llegada de la familia hasta el límite de alcanzabilidad de las cinéticas comprometidas y declarar la deuda por caso. Se resuelve **con D0**. |
| **Fundamento** | §1.2: la frecuencia de llegada depende sólo de intrínseca y deuda; la banda se derivó con un repago que el perfil ya no usa; su propio texto deja ese límite a decisión docente. |
| **Alternativas** | (a) ampliar la banda y declarar (recomendada); (b) reabrir la ganancia (Fase 2, cara, **ya no hace falta**); (c) dejarla, declarado. |
| **Consecuencia** | Tratado: −16 y −10 /min. Sin tratar: +11 y +12. Hoy: **19/20** sólo suben y **1/20** no se mueve. |
| **Qué necesito de ti** | Sólo lo de D0. La ampliación de la banda es **consistencia técnica**: la banda contradice al perfil. |

### D2 · Frecuencia respiratoria

| | |
|---|---|
| **Recomendación** | **No tocar sus coeficientes.** Se mueve con D0. Tú fijas **qué parte de la taquipnea de llegada es acidosis** y qué parte es dolor, anemia y ansiedad. |
| **Fundamento** | El mecanismo es correcto y ya trae su propia protección contra la bradipnea. Con el exceso de lactato en el punto medio y sin deuda de llegada, la mujer tratada caía a 14,9 /min, el piso ventilatorio: eso dice que el punto medio **atribuye a la acidosis demasiada** parte de la taquipnea. |
| **Alternativas** | (a) sólo D0 y fijar la fracción atribuible; (b) ajustar `rr_per_lactate` o el piso — **no recomendado**; (c) dejarla. |
| **Consecuencia** | Con D0: tratado 26 → 36,5 y sin tratar → 38,8 en el varón. **Sigue subiendo en el tratado**, porque el lactato sube mientras el sangrado siga: es internamente coherente, y si te parece excesivo, se corrige bajando la fracción atribuible. |
| **Qué necesito de ti** | **Juicio clínico, un número por caso:** cuántas respiraciones de las 26 (y de las 24) explica la acidemia. |

### D3 · Saturación

| | |
|---|---|
| **Recomendación** | **Se queda exactamente como está**, y se declara la limitación. |
| **Fundamento** | En hemorragia digestiva no hay agua pulmonar: el intercambio gaseoso está intacto. El contenido arterial es `1,34 · Hb · SaO₂ + 0,003 · PaO₂`; con Hb 6,3 y SpO₂ 97 % el contenido está a la mitad y la saturación **no lo refleja**. Hacerla responder sería introducir un error. |
| **Alternativas** | (a) dejarla y declarar; (b) acoplarla a la entrega o a la hemoglobina — **sería un error clínico**. |
| **Consecuencia** | Ninguna: 20/20 iguales. Cambia sólo que la pantalla de revisión lo diga. |
| **Qué necesito de ti** | Un «sí» de trámite. **Es la única que no cambia nada.** |

### D4 · Consciencia

| | |
|---|---|
| **Recomendación** | **Partirla en dos.** Primero: **una sola lectura** en el encuentro (la del mecanismo compartido), y retirar la escalera de presión heredada — eso es **E6** y no necesita fisiología nueva. Después, y aparte: acoplar el estado neurológico a la entrega, que **sí** es una Enmienda del núcleo. |
| **Fundamento** | Conviven tres lecturas; el canal neurológico compartido vale cero en las veinte trayectorias; la sala **nunca pasa de «Somnoliento»** en los 160 puntos de decisión y dice «Alerta» con PAM 45. La literatura no da un umbral de presión (el límite de autorregulación humano va de 40 a 90 mmHg y se desplaza con la hipertensión crónica), razón de más para que el nivel salga de un mecanismo y no de una cifra de presión. |
| **Alternativas** | (a) una sola lectura ahora y el mecanismo después (recomendada); (b) las dos a la vez; (c) dejar las tres, declarado. |
| **Consecuencia** | Unificar afecta a **8 trayectorias** y a **25 de 160** puntos; en 4 de ellos la sala dice «Alerta» donde el mecanismo dice «Arreactivo». Las otras 12 no cambian. |
| **Qué necesito de ti** | **Cuál de las lecturas ve el residente.** Eso es tuyo. Lo demás es mecánica. |

### D5 · Perfusión (relleno capilar)

| | |
|---|---|
| **Recomendación** | **No tocar la ganancia del relleno.** Revisar la respuesta del **gasto** a precarga frente a poscarga. Y **proteger el signo**: que el relleno empeore con noradrenalina y mejore al suspenderla. |
| **Fundamento** | Medido en un solo paso: la presión relativa sube +10,8 % mientras el gasto baja −6,9 %. El desbalance está en el gasto (+6,8 % por 1 L + 2 U contra −6,9 % por 5 mcg/min), no en el relleno; subir la ganancia escala las dos ramas por igual y no corrige nada. |
| **Alternativas** | (a) revisar la respuesta del gasto (recomendada); (b) subir la ganancia del relleno — **no corrige el problema**; (c) dejarlo, declarado. |
| **Consecuencia** | Afecta a las que transfunden y a todas las que usan vasopresor. Es la única variable que hoy diverge de la sala **en el sentido correcto**: la sala llega a 2,0 s en plena hemorragia. |
| **Qué necesito de ti** | **Autorizar abrir la respuesta de la bomba.** La magnitud se deriva después y vuelve a revisión. |

### D6 · Control definitivo de la fuente

| | |
|---|---|
| **Recomendación** | Implementar hemostasia **incompleta y resangrado**, pero **después** de D0 y D4, y **no** en este ciclo. |
| **Fundamento** | El inventario existe y nunca se ejerce (`bleeding_fraction` 1,0 y `controlled_at` nulo en todos los minutos de todas). Y hay **anclas publicadas utilizables**, cosa que no pasa con D5: resangrado ~12 % a tres días en úlceras de alto riesgo, < 10 % global con inhibidor de bomba, 8,94 % agrupado (3,93–21,05 %). Hemostasia **completa sola sería peor que nada**: enseñaría que la endoscopia resuelve. |
| **Alternativas** | (a) no implementarlo y mantener la frontera; (b) hemostasia completa — **desaconsejada**; (c) incompleta con resangrado (recomendada). |
| **Consecuencia** | Hoy **20/20** terminan igual, en la frontera, a las dos horas. Con (c) el encuentro dejaría de terminar siempre en el mismo sitio y aparecería la reevaluación tras el control, donde vive la otra mitad del razonamiento de manejo. |
| **Qué necesito de ti** | **La decisión de abrirlo**, y antes de eso: la interconsulta de gastroenterología **ya alcanza el control definitivo en la página viva y nunca fue revisada**. Hay que revisar esa puerta primero. |

### D7 · La pérdida de sangre no depende de la presión *(nueva)*

| | |
|---|---|
| **Recomendación** | **Declararla ahora** como limitación; acoplarla **sólo junto con D6**. |
| **Fundamento** | Medido: los caminos F (sistólica 99,7) y H (sistólica 83,6) pierden **134,6 mL idénticos** al minuto 15. Sin acoplamiento, el modelo no puede representar por qué existe la hipotensión permisiva, y la escalada de vasopresor sin volumen termina con **mejor** presión que no hacer nada. La guía europea de 2023 la pone como estrategia por omisión hasta el control, pero la evidencia de daño es **mecanicista, no de ensayos**: no hay magnitud publicada. |
| **Alternativas** | (a) declarar; (b) acoplar la pérdida a la presión. |
| **Consecuencia** | Afecta al **significado** de las 8 trayectorias con vasopresor y volumen insuficiente. |
| **Qué necesito de ti** | Nada ahora. Vuelve contigo con D6. |

---

## 3. Qué necesita realmente tu intervención

**Sí, y es juicio clínico irreducible:**

1. **D0 — cuán enfermos llegan los dos pacientes** (la deuda de llegada por caso). Desbloquea D1, D2 y el lactato.
2. **D2 — qué parte de la taquipnea de llegada es acidosis**, un número por caso.
3. **D4 — cuál de las tres lecturas de consciencia ve el residente.**
4. **D5 — autorizar que se abra la respuesta de la bomba** a precarga frente a poscarga.
5. **D6 — abrir el control de la fuente**, y antes revisar la puerta de gastroenterología que ya existe.

**No, basta un «sí» de trámite:**

6. **D3 — la saturación se queda como está.** No cambia nada en 20/20.

**No, es consistencia técnica y la puedo hacer sin ti:**

7. **Ampliar la banda de deuda de llegada** hasta el límite de alcanzabilidad: la banda se derivó con un repago de
   60 min y el perfil comprometido repaga con 120. La banda **contradice** al perfil; alinearlas no es una decisión
   clínica. Lo que sí es tuya es **qué valor se declara dentro** de ella (eso es D0).
8. **Regenerar las veinte trayectorias** con lo que decidas y traerlas de vuelta a esta misma revisión.
9. **La mecánica de E6** (retirar el ocultamiento) una vez decidido D4, y la construcción de la región y sus testigos.

**No, y sigue pendiente por tu indicación expresa:** la política de retención y el piloto con residentes.

---

## 4. Lo que este informe no hace

No resuelve ninguna decisión, no elige ninguna magnitud, no amplía ninguna autoridad, no abre ninguna Enmienda, no
toca `clinical_core/` ni el lector, no cambia ninguna pantalla, no inicia el piloto y **no registra ninguna revisión
humana**: la revisión docente de E4 sigue en **cero trayectorias**.
