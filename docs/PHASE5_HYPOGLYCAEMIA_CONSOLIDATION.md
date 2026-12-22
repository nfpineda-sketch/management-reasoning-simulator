# La hipoglucemia, consolidada sobre el núcleo común (2026-12-22)

**Qué es.** La tercera familia clínica corriendo por el núcleo común y ejercitando, por primera vez, el **sustrato
cerebral de la Enmienda 5** —que existe exactamente para ella y cuyo canal de entrada no se movía en ninguna corrida
publicada—, con dos hallazgos materiales que la medición produjo y que nadie encargó.

**Qué no es.** No es una revisión: ninguna persona docente ha visto ninguna de estas trayectorias. No registra la
familia en la sombra, no elige mapeo, ganancia ni regla, no cambia ninguna pantalla y no amplía ninguna autoridad.

**Lo provisional, dicho con precisión.** Las magnitudes de la glucemia **ya están aprobadas por docencia**
(`docs/HYPOGLYCEMIA_MAGNITUDES.md`, decisión del 2026-09-20) y se reutilizan **sin cambiar**. Lo provisional es
reutilizarlas **dentro del núcleo común**, que es una decisión de modelado distinta: la sala las aplica a su propia
variable con una lectura escalón de la consciencia, y el núcleo las aplica a `Channel.GLUCOSE` con una carga que se
integra en el tiempo. Mismos números, lectores distintos.

**Derivado, no escrito a mano.** Cada cifra sale del arnés y la huella de la §6 lo comprueba.

## 0 · La respuesta, en cuatro frases

**El canal se mueve.** El ciclo anterior midió que `glucose` «no se mueve en ninguna de las diez corridas publicadas,
de modo que un lector declarado se alcanza cada minuto y su entrada es estructuralmente no disponible». Con esta
familia se mueve, y el lector llega a algo.

**Y el curso es el de la sala, exactamente.** Con las magnitudes aprobadas, el núcleo da **126 / 102 / 78** en la
sulfonilurea a los minutos 20 / 60 / 100 y **133,2 / 129,2** con la ampolla a los 10 / 60, que es lo que la tabla
publicada de la sala dice: **126 / 102 / 78** y **133 / 129**. El curso sin tratar también: **32,4 / 30,8** a los 20 y
los 40, contra **32 / 31**. Eso no se ajustó: sale de reutilizar las constantes.

**La regla de composición de la enmienda no se puede decidir en esta familia, y se dice con el número.** Las tres
—`MAXIMUM`, `BOUNDED_SUM`, `OXYGEN_PRIORITY`— dan **una** lectura en los tres casos, porque sólo pueden diferir donde
las **dos** cargas son positivas y la carga de **entrega** vale cero en los **61** minutos de los tres. Sobre un par
declarado **sintético** sí son tres funciones distintas: 0,8 · 1,0 · 0,4.

**El piso neurológico del arribo impide que la recuperación se vea.** Con la glucemia corregida y la carga del
sustrato de vuelta en **cero**, la sala lee «alerta» en **55** minutos y el núcleo en **0**: el término estático del
máximo que el núcleo compone es el piso del nivel de consciencia del arribo, y en una familia cuyo sentido educativo
es que el deterioro es **reversible** eso significa que la recuperación no es representable en la lectura.

## 1 · Qué corre, y por dónde

* **el canal es del núcleo**: `Channel.GLUCOSE` (C11, límites `(15, 350)` ya ADOPTADOS). **Ningún módulo del núcleo lo
  escribe hoy**; los dos escritores de esta capa viven **fuera** del núcleo y usan su interfaz de provenance
  (`ChannelDelta`), igual que `runtime_tone_support` usa la del soporte vasoconstrictor;
* **el lector es del núcleo**: `cerebral_substrate.substrate_burden` y `combine_reversible`, con los tres campos tal
  como el perfil de la corrida los declara;
* **la escala observable es del núcleo**: `systemic_consciousness.category_index`, y la lectura la hace la capa que ya
  existe (`development_cerebral`), que no se reimplementa. **Ningún corte se mueve.**

Los dos escritores escriben **un solo canal** y nada más —ni estado mental, ni frecuencia cardíaca, ni lactato—, y
una prueba lo comprueba contribución por contribución.

| qué | medido |
|---|---|
| adaptador | `hypoglycemia/P5-1D`, **no registrado** |
| casos | `hypoglycemia_28m`, `hypoglycemia_76f`, `hypoglycemia_54m_thiamine` · los tres se anclan |
| órdenes mapeadas | `dextrose`, `oxygen` |
| huecos declarados | **7**: `glucagon`, `octreotide`, `thiamine`, `oral_carbohydrate`, `dextrose_infusion`, `vascular_access`, `fluid` |
| lo que el mapeo no lee de la dextrosa | `route`, `concentration_percent` |

**La causa de cada caso es la regla del motor, citada.** `glucose_rescue._own` decide la causa con
`bool(case["recurrence_risk"])`; de ahí salen los `-0,6` de la sulfonilurea en la mujer de 76 años y los `-0,08` de
los otros dos. No es una heurística de esta capa.

## 2 · Las tres reglas de la Enmienda 5, medidas

| caso | lecturas distintas | minutos con **las dos** cargas positivas | minutos con sustrato positivo | minutos con carga de entrega positiva |
|---|---|---|---|---|
| `hypoglycemia_28m` | **1** | **0** | 6 | **0** |
| `hypoglycemia_76f` | **1** | **0** | 11 | **0** |
| `hypoglycemia_54m_thiamine` | **1** | **0** | 7 | **0** |

**Que no es que las reglas sean la misma función.** Sobre el par `(entrega 0,40, sustrato 0,80)` —declarado
**sintético**, porque ningún arribo del banco lo produce— dan **tres** valores distintos: `MAXIMUM` 0,8,
`BOUNDED_SUM` 1,0, `OXYGEN_PRIORITY` 0,4.

**Qué decide la regla, entonces.** Un paciente con **las dos** cargas a la vez. Esta familia aporta la del sustrato y
deja la de entrega en cero; las familias con déficit de entrega dejan el sustrato en cero. **Ningún caso del banco
produce las dos**, y por eso la regla sigue siendo una decisión docente sin material que la discrimine.

## 3 · Los dos mapeos candidatos, contra la escala de la sala

Comparados como **función** del valor instantáneo, sin integrar y sin el piso, porque lo que esta medición pregunta es
si las dos escalas coinciden. 106 glucemias de 15 a 120 mg/dL.

| mapeo | puntos | coincide | difiere | mayor separación |
|---|---|---|---|---|
| `LINEAR_BETWEEN_THE_ROOM_THRESHOLDS` | (70 → 0), (25 → 1) | **82** | 24 | 1 categoría |
| `KNOTTED_AT_THE_ROOM_THRESHOLDS` | (70 → 0), (45 → 0,50), (25 → 0,80) | **92** | 14 | 1 categoría |

Los dos están anclados en los **mismos tres umbrales ya aprobados** de la sala; lo que los distingue es la forma entre
ellos. Ninguno se elige. El segundo coincide más, y a cambio **asume** que las categorías de la sala y los cortes del
núcleo son la misma escala, que es una afirmación de modelado y no una medición: por eso va dicho en su propia
declaración y no en una nota.

**La ganancia es la identidad** (1,0): no es una magnitud elegida sino la ausencia de una, porque el mapeo ya entrega
una fracción en [0, 1] y 1,0 es el único peso que la conserva. Es el mismo argumento con el que el ciclo anterior
mapeó la única señal aguda que no exigía elegir nada.

## 4 · El piso del arribo, que es el hallazgo material

| caso | nivel de arribo | piso | minutos con la glucemia ≥ 70 | la **sala** lee «alerta» en | el **núcleo** lee «alerta» en | la carga del sustrato vuelve a 0 |
|---|---|---|---|---|---|---|
| `hypoglycemia_28m` | 1 · Somnoliento | 0,25 | 55 | **55** | **0** | sí |
| `hypoglycemia_76f` | 2 · Obnubilada | 0,50 | 55 | **55** | **0** | sí |
| `hypoglycemia_54m_thiamine` | 1 · Somnoliento | 0,25 | 55 | **55** | **0** | sí |

**Por qué.** El núcleo compone la consciencia por un **máximo** y uno de sus términos es `primary_neurologic`, que
incluye `ARRIVAL_FLOOR[nivel de consciencia del arribo]`. Ese piso es **estático en el encuentro**. El mecanismo se
corrige del todo —la carga del sustrato vuelve a cero— y la **lectura** no puede bajar del piso.

**Lo que esto no es.** No es un defecto de esta capa, que no toca ningún corte, ni una afirmación de que el piso esté
mal: para una lesión neurológica **primaria** —que es para lo que se escribió— es exactamente lo que debe hacer. Lo
que la medición dice es que en una familia cuyo deterioro es **reversible** el mismo piso vuelve la recuperación
inobservable, y que el núcleo no distingue hoy entre un nivel de arribo que es una lesión y uno que es un síntoma.

## 4bis · La sensibilidad, medida y no prometida

La marca de provisional promete sensibilidad, así que aquí está, sobre lo que la sala **muestra** —la glucemia en
enteros y la categoría de consciencia— y no sobre un coma flotante. El testigo central **es** la tabla aprobada
(factor 1,0), de modo que reproduce el curso publicado exactamente; los otros dos son la mitad y el doble.

| caso | lecturas de glucemia distintas **en la pantalla** | glucemia final · bajo / central / alto | separación | lecturas de **consciencia** distintas |
|---|---|---|---|---|
| `hypoglycemia_28m` | **3** | 81,6 · 129,2 · 224,4 | **142,8** | **1** |
| `hypoglycemia_76f` | **3** | 70,0 · 102,0 · 166,0 | **96,0** | **1** |
| `hypoglycemia_54m_thiamine` | **3** | 79,6 · 127,2 · 222,4 | **142,8** | **1** |

**Y eso confirma el hallazgo de la §4 por el otro lado.** La magnitud reutilizada es la que más cambia la glucemia
—entre la mitad y el doble hay de 96 a 143 mg/dL de diferencia— y **no cambia nada** de lo que el núcleo lee como
consciencia: la misma categoría en los tres testigos, en los tres casos, porque el piso del arribo la fija. Si lo
único que importa clínicamente de esta familia es el nivel de consciencia, hoy el núcleo lo lee igual se calibre como
se calibre.

## 5 · Lo que la sala muestra y el núcleo no lee, declarado

Cinco cosas, cada una con la razón por la que no se le buscó un parecido: la **caída de 18 latidos** cuando la glucemia
pasa de 70 (el núcleo no tiene vía de glucosa a frecuencia cardíaca), la **convulsión** bajo 40 mg/dL con su período
postictal, el **rebote por sobrecorrección** sobre 200 mg/dL en un páncreas que responde, la **encefalopatía de
Wernicke** cuando la glucosa se da sin tiamina, y la **vía que no está en la vena** (el núcleo no lee ruta).

## 6 · La compuerta de la secuencia única: esta familia **no** la pasa

| arribo | cursos que la sala distingue de esperar | cuáles |
|---|---|---|
| `hypoglycemia_28m` | **1** | `dextrose` |
| `hypoglycemia_76f` | **1** | `dextrose` |
| `hypoglycemia_54m_thiamine` | **1** | `dextrose` (la tiamina no se distingue de esperar) |

El mínimo es **2**. La familia que mejor ejercita el mecanismo que la Enmienda 5 existe para leer es, a la vez, la que
la compuerta de la secuencia única rechaza. Es la misma tensión que `TD-353` publicó desde el otro lado, con una
familia más en la lista.

## 7 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni los baselines, ni
  `validation/`, ni ningún registro sellado.
- No eligió mapeo, ganancia ni regla de composición, y no movió ningún corte de la escala observable.
- No registró la familia en la sombra, no amplió ninguna autoridad y no cambió ninguna pantalla.
- No rellenó ningún hueco: declaró siete.
- No usó ningún modelo de lenguaje en ninguna ruta.

---

## Apéndice técnico

- **Dónde vive.** `phase5_families/hypoglycaemia.py` y `phase5_families/arrival.py`, fuera de `clinical_core/`.
  Pruebas: `test_phase5_hypoglycaemia.py`, **35**.
- **Qué se reutiliza y no se reimplementa.** La lectura cerebral, de `development_cerebral`; el anclaje del arribo, con
  las reglas que el núcleo publica; la causa de cada caso, de la regla del motor; las magnitudes, de la tabla aprobada.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj; dos corridas dan lo mismo.
- **Deuda que este documento nombra.** La que esta línea abre: `TD-391` (el piso del arribo) y `TD-392` (la regla sin
  material que la discrimine). `TD-353` queda tocada desde este lado.
- **Huella de lo medido:**

  - `hypoglycaemia_consolidation_v1` → `ef02709be45e0f5ad496daf897963318efc218587952189aabb2286f919892ed`

**Sin:** fisiología nueva, mapeo o regla elegidos, familia registrada, autoridad ampliada, pantalla cambiada, registro
sellado, revisión humana, IA, puntaje ni piloto.
