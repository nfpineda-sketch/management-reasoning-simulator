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

**103 → 25.** Las dos subidas **no son retrocesos de calidad** y las dos tienen causa medida: las 16 del pico de
119 son el costo de que la Enmienda 8 entrara en `clinical_core/` entre las dos corridas (seis de sus siete
causas eran pines que envejecieron ese mismo día), y las 3 de la última son el costo de registrar la duodécima
familia, que mueve censos que cuentan familias. **Integrar sube el número antes de bajarlo**, y es la tercera vez
en la noche que se mide el mismo patrón.

Desglose de las 28, medido y no estimado: **13** son controles negativos mordiendo bajo la vista previa —es su
trabajo—, **4** ya están cerradas en integraciones posteriores que esa corrida no vio, **1** está en curso,
**3** son decisión docente declarada, **6** las destapó la duodécima familia y tienen línea abierta, y **1**
tiene dueño conocido. **Lo que queda del nivel 3 es casi todo decisiones, no defectos.**

## 2. Observables de GI: las cinco clases, que no son lo mismo

El mandato prohíbe tratar como equivalentes cuatro cosas. La medición las separa en cinco, que es más fino:

| clase | ANTES | DESPUÉS | cuáles |
|---|---|---|---|
| producido por el núcleo (en sombra) | 9 | **9** | `sbp`, `dbp`, `map`, `hr`, `spo2`, `respiratory_rate`, `crt`, `hemoglobin_g_dl`, `lactate_mmol_l` |
| número del núcleo con **etiqueta heredada** | 3 | **3** | `extremities`, `mental_status`, `peripheral_perfusion` |
| el núcleo **se niega** para este perfil | 3 | **3** | `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` |
| el núcleo produce **otra** cantidad | 1 | **1** | `respiratory_support` |
| **no representado** por el núcleo | 1 | **1** | `work_of_breathing` |

**El censo de GI no se movió, y la razón está medida en los dos casos que el mandato nombra:**

- **El tripleto ácido-base es alcanzable.** Diez de las once familias con adaptador declaran la misma terna de
  ganancias y GI es la única que la deja en nada; declararla movería **exactamente tres** campos y ninguno más.
  **No se declaró porque copiar el número de otra familia es elegir una magnitud para ésta**, y eso es `GI-D3`,
  una decisión clínica que el mandato reserva. Es la diferencia entre integrar fisiología y rellenar una casilla.
- **`work_of_breathing` no es alcanzable hoy, y ahora con la cifra:** el distrés respiratorio vale **0,0 en 23 de
  los 25** casos anclables y sólo se mueve en neumonía, así que escritor y lector coinciden en una sola familia.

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

Las dos que faltan siguen siendo la hemostasia endoscópica y la norepinefrina a tasa absoluta. **Ninguna
dependencia heredada se retiró**, y conviene decirlo sin adorno: retirar una exige que el núcleo tenga autoridad
sobre esa fila, y la autoridad está cerrada por la misma compuerta del punto 2.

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
