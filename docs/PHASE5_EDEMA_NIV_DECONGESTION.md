# El edema pulmonar cardiogénico con ventilación no invasiva y descongestión (2026-12-22)

**Qué es.** La cifra que definía a `R1-04` —«la intersección entre lo que la sala muestra y lo que el núcleo mapea es
**vacía**»— medida otra vez con un blanco en el núcleo para la VNI y para la descongestión. Ya no es vacía:
**{`niv`, `nitroglycerin`}**, medido. Con el adaptador registrado sigue siendo vacía, y eso también se mide.

**Qué no es.** No enciende el reclutamiento (P2K-3), que sigue apagado. No elige testigo. No registra nada: el
adaptador registrado `pulmonary_edema/P3-141` queda igual, con la VNI como hueco declarado. Ninguna persona docente ha
revisado nada de esto.

**Derivado, no escrito a mano.** Cada cifra sale del arnés y la huella de la §6 lo comprueba.

## 1 · Cuál es el blanco de la VNI, y por qué no es el reclutamiento

El reclutamiento está apagado y encenderlo es **fisiología nueva del núcleo**, no un mapeo. Pero el núcleo ya tiene una
coordenada común para una parte de lo que la VNI hace, y ninguna familia la escribe: la **eficiencia de la mecánica
respiratoria** (`aux.mechanics_efficiency`, P2S-2), que es literalmente `VA / VA_ref` y cuya interfaz de escritura el
núcleo ya publica. El propio núcleo dice de ella: «no family writer exists: no asthma obstruction, oedema mechanics or
opioid writer». La VNI de esta familia es ese escritor.

**Eso no es decir que la VNI sea sólo mecánica.** Es decir que de todo lo que hace, el núcleo de hoy tiene coordenada
para una parte, y que esa parte basta para que el ciclo de anticipación y reevaluación tenga algo que leer. Lo que
sigue sin leerse va declarado: el **reclutamiento**, el **trabajo respiratorio** (sigue sin canal; lo que hay ahora es
una eficiencia que la orden mueve, y si el trabajo respiratorio de la sala es una **observación** de esa eficiencia es
una decisión docente que aquí **no** se afirma), la **descarga de precarga** por la presión intratorácica, y la
**intolerancia a la mascarilla**.

## 2 · Dos campos declarados, medidos y no supuestos

El perfil comprometido del edema deja `respiratory_mechanics` en `False`, y el núcleo **rechaza** un cambio de mecánica
mientras lo esté: no es una preferencia de esta capa, es una negativa que la prueba provoca y lee («the respiratory
mechanics candidate is off»). Deja además `respiratory_quotient` en `None`, de modo que la saturación no responde a la
ventilación en absoluto.

Una **copia de desarrollo** declara los dos: el candidato de mecánica (ya certificado, P2S-2, el mismo que llevan los
perfiles de asma y de opioide) y el cociente respiratorio sintético del propio núcleo
(`oxygenation_link.SYNTHETIC_R = 0,8`, su `SYNTHETIC_PHYSIOLOGIC_REFERENCE`). Los dos se nombran en la huella de cada
corrida. El perfil comprometido no se toca, y una prueba lo comprueba después.

## 3 · La intersección, recalculada

| qué | medido |
|---|---|
| lo que la sala muestra con lectura posterior | `fluid`, `nitroglycerin`, `niv` · **citado** de `docs/PHASE4_EDEMA_R1_04.md` §3 |
| lo que el adaptador **registrado** mapea | `oxygen` |
| lo que el de **desarrollo** mapea | `diuretic`, `nitroglycerin`, `nitroglycerin_bolus`, `niv`, `oxygen` |
| lo que el núcleo **alcanza con lectura posterior** | los cinco |
| intersección con el registrado | **vacía** |
| **intersección** | **`nitroglycerin`, `niv`** |

Y el horizonte de cada orden mapeada, en el núcleo, a 60 minutos:

| orden | primera diferencia | veredicto | canales que movió |
|---|---|---|---|
| `niv` | **6** | se ve y queda lectura posterior | `delivery_rel`, `mechanics_efficiency`, `paco2`, `spo2` |
| `nitroglycerin` | 6 | se ve y queda lectura posterior | `delivery_rel`, `lung_water`, `spo2` |
| `nitroglycerin_bolus` | 6 | se ve y queda lectura posterior | `delivery_rel`, `lung_water`, `spo2` |
| `diuretic` | 6 | se ve y queda lectura posterior | `delivery_rel`, `lung_water`, `spo2` |
| `oxygen` | 6 | se ve y queda lectura posterior | `delivery_rel`, `spo2` |

**Sólo la VNI llega a la mecánica y sólo ella mueve la PaCO2; sólo la descongestión llega al agua pulmonar.** Las dos
cosas se comprueban por separado, de modo que ninguna orden se cuela en el canal de otra.

## 4 · La forma del escritor: por qué se rechazó una forma, no una magnitud

El núcleo compone las mecánicas **multiplicativamente y sin cinética** («it stays where its writers leave it»). Un
factor constante por minuto, por tanto, **compone sin techo**: 1,01 por minuto llega a **1,73** en 55 minutos. Eso no
es una magnitud que hubiera que elegir, es una forma que había que rechazar.

| forma | qué pasa |
|---|---|
| **aproximación de primer orden** · la del arnés | el escritor emite la **razón** que lleva la eficiencia a donde una aproximación de primer orden dice: topada por el objetivo declarado, y una retirada se representa gratis |
| **un escalón al empezar** | también acotada, pero el efecto entero llega en el minuto siguiente a la orden, que es justo lo que quita el sentido al ciclo de reevaluar antes de que el efecto esté completo |
| **un factor constante por minuto** | rechazada: compone hasta 1,73 en 60 minutos |

Una VNI retirada devuelve la eficiencia a la de llegada, y el nivel del escritor **nunca** pasa de su objetivo: las dos
cosas se comprueban en los tres testigos.

## 5 · La sensibilidad, y lo que una persona VE

La pregunta no es cuántas lecturas distingue el coma flotante, sino cuántas distingue la **pantalla**: dos testigos que
sólo se separan por debajo de la resolución con que la sala muestra un campo no se separan en el encuentro, y elegir
entre ellos no cambiaría nada de lo que alguien ve.

| región | lecturas distintas en coma flotante | **en la pantalla** | valor final de cada testigo (SpO2) | separación |
|---|---|---|---|---|
| **VNI** (1,10 / 1,30 / 1,60) | 3 | **3** | 81,63 · 86,63 · 90,16 | **8,53 puntos** |
| **descongestión** (0,0025 / 0,005 / 0,01) | 3 | **2** | 78,71 · 78,71 · 78,71 | **0,00** |

**La VNI es observable en el encuentro y la descongestión no acaba de serlo.** `TD-352` midió que con la terapia en el
minuto 30 sólo dos de los tres testigos se separan; con el mapeo nuevo y la terapia en el minuto 5, sigue siendo **dos
de tres** y el valor final es el **mismo** en los tres. No mejora, y se dice con el número.

## 6 · Dos cosas que siguen igual y hay que decir

**La sistólica no se mueve.** Ni sin tratar, ni con VNI, ni con nitroglicerina, ni con las dos: **218,0** de principio a
fin, con una excursión de **0,00** en los cuatro brazos. `FD-FAM2-03` midió eso con lo único que el núcleo mapeaba
entonces; con los blancos nuevos **no cambia**. Dos expectativas del ciclo declaran que la sistólica baje, y siguen sin
lector.

**La frecuencia respiratoria del núcleo no es la autorizada.** El caso declara **38** por minuto y el impulso
respiratorio común expresa **18,29** en el arribo: una diferencia de **19,71**. No es un defecto de esta capa y no se
corrige aquí; hace falta decirlo porque **diez** de las veinticuatro expectativas del ciclo nombran la frecuencia
respiratoria y la lectura que el núcleo les daría no empieza donde la sala empieza.

## 7 · Lo que esta línea no hizo

- No tocó la fisiología: ni `clinical_core/`, ni el lector, ni los baselines, ni `validation/`, ni ningún registro
  sellado; no encendió el reclutamiento y no movió ningún corte.
- No eligió ningún testigo —ni de la VNI ni de la descongestión— y no alargó el encuentro para que algo se viera.
- No registró nada: `ADAPTERS` sigue con `pulmonary_edema/P3-141` y su VNI sigue siendo un hueco declarado.
- No amplió ninguna autoridad, no cambió ninguna pantalla y no sometió nada a revisión.
- No usó ningún modelo de lenguaje en ninguna ruta.

---

## Apéndice técnico

- **Dónde vive.** `phase5_families/edema_support.py`, fuera de `clinical_core/`. El adaptador de desarrollo es una
  **subclase** del registrado a propósito: el arribo, el perfil base, el escritor de familia y el mapeo de la
  descongestión son los mismos, y lo único que añade es la VNI y los dos campos que la hacen legible. Pruebas:
  `test_phase5_edema_support.py`, **25**.
- **La región de la VNI.** Tres magnitudes, cada una con cotas, unidad, fundamento, supuesto, incertidumbre,
  confianza (todas por debajo de 0,80: ninguna región estrecha se adopta) y falsador. **Ninguno de los dos extremos es
  un límite de detección, y eso se mide en vez de suponerse**: con sondas por debajo de la cota inferior —1,02, 1,04,
  1,06 y 1,08— las cuatro **se separan igual** a la resolución con que la sala muestra la saturación (1,05 puntos ya
  con 1,02, contra el curso sin tratar), así que el 10 % es un juicio sobre lo que una ventilación no invasiva útil
  hace y **no** lo mínimo que esta capa puede ver. El 60 % es donde la mascarilla sola estaría haciendo por la
  ventilación alveolar efectiva más que los 38 respiros por minuto del propio paciente, que es una afirmación que esta
  etapa no puede defender.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj; dos corridas dan lo mismo.
- **Deuda que este documento toca.** `TD-352` (medida otra vez, no mejora), `FD-FAM2-02` (la intersección, resuelta
  por el lado del blanco), `FD-FAM2-03` y `FD-FAM2-04` (siguen abiertas, con el número). Abre `TD-393` y `TD-394`.
- **Huella de lo medido:**

  - `edema_niv_decongestion_v1` → `5feaaaa786152e52afb27b51d655d89c07df8a1298d1a6ee565f7d9de3ee4fda`

**Sin:** fisiología nueva, testigo elegido, reclutamiento encendido, familia registrada, autoridad ampliada, pantalla
cambiada, registro sellado, revisión humana, IA, puntaje ni piloto.
