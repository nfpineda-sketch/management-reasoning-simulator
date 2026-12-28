# El techo de la consciencia: una escalera declarada, no un mecanismo

**Fecha:** 2026-12-28 · **Arnés:** `test_consciousness_ceiling.py` (8 pruebas, sólo lectura) · **Estado:** medido.
**Nada encendido, ningún corte elegido, `clinical_core/` sin tocar.**

`TD-516` dejó una medición sin explicar: con el enlace de hipoventilación declarado como sonda, `opioid_35m` llega a
**SpO₂ 21 %** con pulso y ritmo sinusal, y su **consciencia se queda en 2**. La causa está medida y no es que falte
gravedad.

---

## 1 · De dónde sale el nivel hoy

Las diez corridas certificadas corren con la **Enmienda 2 apagada** (`amendment_2 is None`), y en esa rama
`clinical_core/derived.py` calcula:

```
nivel = max(nivel de llegada, escalera de presión(PAS), escalera de oxígeno(SpO₂))
```

No hay mecanismo: hay tres declaraciones y un máximo.

## 2 · Las dos escaleras, idénticas en las diez y las dos topadas en 2

| escalera | umbrales | techo |
|---|---|---|
| presión | `< 80 → 1`, `< 65 → 2` | **2** |
| oxígeno | `< 87 → 1`, `< 80 → 2` | **2** |

**Las diez corridas declaran exactamente las mismas dos escaleras.** Y el techo que cada una puede alcanzar hoy es
**2 en las diez**:

| corrida | nivel de llegada | techo |
|---|---|---|
| `acs_70f_left_main`, `asthma_24f`, `gi_bleed_57m`, `gi_bleed_72f`, `pulmonary_edema_58m`, `pulmonary_embolism_61m`, `pulmonary_embolism_33f` | 0 | 2 |
| `asthma_49m` | 1 | 2 |
| `opioid_35m`, `opioid_67f` | **2** | 2 |

**Ninguna corrida puede alcanzar el nivel 3 (`UNRESPONSIVE`) por mucho que el paciente empeore.** El techo es
`OBTUNDED`, y es un techo **declarado**.

## 3 · Los dos opioides están clavados desde el minuto 0

`opioid_35m` **llega** ya en 2. En noventa minutos se ve **un solo** valor de consciencia mientras la saturación
recorre casi sesenta puntos (80,0 → 21,1). Lo mismo en `opioid_67f`. No es la casualidad de un caso.

## 4 · El nivel que falta existe, y está apagado

El mecanismo común **sí** tiene un cuarto nivel: `CATEGORIES = (NO_MATERIAL_OBSERVABLE_IMPAIRMENT, SOMNOLENT, OBTUNDED,
UNRESPONSIVE)` con cortes `(0,25 · 0,50 · 0,80)`, y el deterioro es el **máximo** de tres contribuyentes (estado
neurológico primario, carga sistémica `F`, colapso establecido). Pedirle al mecanismo que lea una corrida publicada
**falla**, porque la enmienda no está declarada — y ésa es justamente la prueba de que el techo viene de que el
mecanismo no corre.

> Así que el techo **no es una decisión sobre la consciencia**: es una consecuencia de que el mecanismo común esté
> apagado por omisión. Esto explica, con una causa medida, lo que el registro de E4 ya había observado: que «la sala
> nunca pasa de *Somnoliento*».

## 5 · El candidato comparable: qué pasaría con el mecanismo declarado

Los tres testigos (`LOW`, `CENTER_REFERENCE`, `HIGH`) **ya existen** y están ratificados sólo para desarrollo.
Declararlos sobre una **copia** del perfil no elige ninguna magnitud, y es la única forma de contestar «¿debería poder
empeorar?» con fisiología en vez de opinión.

**Sí progresa.** Con el mecanismo declarado, `opioid_35m` pasa de 2 a **3 (`UNRESPONSIVE`)**:

| testigo | cruza en el minuto | con SpO₂ |
|---|---|---|
| `HIGH` | **41** | 44,3 % |
| `CENTER_REFERENCE` | **44** | 40,1 % |
| `LOW` | **47** | 35,7 % |

**Los tres testigos dan el mismo veredicto** y difieren sólo en *cuándo*, por **seis minutos** de punta a punta. El
veredicto no depende de elegir uno.

**Quién lo empuja.** El estado neurológico primario del opioide es **plano** (0,500, su propia declaración de llegada) y
lo que sube es la **carga sistémica**: 0,000 → 1,000, que lleva el máximo por encima del corte de 0,80. Es decir, la
consciencia progresa **por la vía común**, no por la escalera del caso.

**Y no infla a las demás.** Con `CENTER_REFERENCE` declarado en las diez corridas, **sólo se mueven las dos del
opioide**; las otras ocho se quedan en 0 o en 1, que es el nivel que su propio estado declarado les da:

| corrida | niveles vistos |
|---|---|
| `opioid_35m`, `opioid_67f` | **2 → 3** |
| `asthma_49m` | 1 |
| `acs_70f_left_main`, `asthma_24f`, `gi_bleed_57m`, `gi_bleed_72f`, `pulmonary_edema_58m`, `pulmonary_embolism_61m`, `pulmonary_embolism_33f` | 0 |

Es la medición de seguridad que haría falta antes de cualquier decisión: encenderlo mueve **dos de diez**, y sólo donde
la sonda de hipoventilación lo empuja.

---

## Lo que queda a decisión docente

1. **Si la escalera declarada debe llegar a 3**, o si el nivel 3 sólo debe venir del mecanismo común.
2. **Si la Enmienda 2 debe declararse** en las familias donde hoy está apagada —lo que es una decisión de autoridad, no
   un número—.
3. **Si un paciente que llega en 2 debe poder empeorar**, que es lo que hoy no puede: su nivel está clavado desde el
   minuto 0.

## Límites

Sólo medición, con copias de los perfiles: nada publicado se mutó. No se tocó `clinical_core/`, el lector, los
baselines, `validation/`, las concesiones ni las instantáneas. Ninguna autoridad se amplió,
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, **nadie ha revisado estas trayectorias**, no hay validación clínica y
el piloto sigue pospuesto.
