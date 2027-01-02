# Los dominios pendientes de GI: nueve, en tres clases

*Línea `phase-17-gi-domains` · 2027-01-02 · `TD-3550`*

## Por qué existe este documento

El mandato del 2027-01-02 autoriza «construir, emitir y activar en desarrollo las concesiones experimentales
necesarias para que el núcleo fisiológico común gobierne efectivamente los dominios pendientes de GI», y enumera
once cosas. Antes de esta capa, el árbol no tenía ninguna lectura de esa lista: no constaba cuántos dominios eran,
qué campo gobernaría cada uno ni qué le faltaba a cada uno. «Activar los dominios pendientes» era una frase sin
denominador, y registrar uno a ciegas habría producido exactamente la ilusión de avance que el punto 33 del mandato
anterior manda no contabilizar como integración fisiológica.

Esta capa **sólo lee**. No registra ningún dominio, no activa ninguna concesión y no cambia nada ejecutable.

## Once cosas, que no son once dominios

Dos de las once son **requisitos transversales**, no dominios: «lectores reales del núcleo» y «sustitución de
escritores heredados» son condiciones que *toda* sustitución necesita, y son precisamente las dos pruebas causales
que `TD-3400` midió como el cuello de botella común —`ITS_READERS_USE_THAT_VALUE` y
`THE_LEGACY_STOPPED_GOVERNING_IT`, nueve celdas en rojo y dos problemas distintos—.

Las otras nueve son dominios. Y no son homogéneos.

## Las tres clases

La clase la decide **dónde vive el valor**, porque de eso depende por qué ruta tendría que escribirse.

| Clase | Dominios | Campos | Qué le falta a la clase |
|---|---|---|---|
| `ROOM_OBSERVABLE` | perfusión, frecuencia cardíaca, frecuencia respiratoria, consciencia | `crt`, `hr`, `respiratory_rate`, `mental_status` (+ `extremities`, `peripheral_perfusion`, `work_of_breathing` derivados) | nada nuevo en la arquitectura: el contrato de `AuthorityDomainSpec` escribe exactamente estos campos, así que le falta su registro, su concesión y su instantánea |
| `LABORATORY_RESULT` | hemoglobina, lactato, ácido-base | `hemoglobin_g_dl`, `lactate_mmol_l`, `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` | **una ruta de escritura que hoy no existe** |
| `INTERNAL_STATE` | balance intravascular, control de la fuente | ninguno | no tienen observable que gobernar: gobiernan **consecuencias** |

Los campos no están inventados: son los que lleva el observable de un encuentro real, y una prueba los comprueba
uno a uno contra esa lista.

## El hallazgo material: el laboratorio no tiene dónde escribirse

Los cinco campos de laboratorio **la sala los nombra y nunca viajan en el estado**. Eso está medido en
`test_integration_metrics_analysis` —`named_by_the_room_and_never_in_the_state`—, no supuesto aquí. La consecuencia
es dura: **no hay campo de `observable` que un dominio de laboratorio pueda poseer**, de modo que el contrato de
propiedad, tal como está escrito, no puede cubrirlos.

Eso explica, con una causa en vez de una impresión, por qué `gi_laboratory` saca **2 de 6** en las pruebas causales
de `TD-3400`. No le falta una concesión: le falta arquitectura. Y explica por qué tratar los nueve dominios como
nueve instancias del mismo problema habría llevado a prometer nueve activaciones cuando tres de ellas necesitan
antes una ruta que no existe.

## El segundo hallazgo: el más cercano no es el más listo

El registro de autoridad admite hoy **dos** dominios:

| Dominio | Concesión | Módulo enrutado | Viva |
|---|---|---|---|
| presión (`sbp`, `dbp`, `map`) | `..._GRANT_V14` | sí | **sí** |
| perfusión (`crt`) | `GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2` | no | no |

La perfusión tiene su concesión **emitida** y sus **cuatro condiciones técnicas cerradas**
(`AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN`, `CERTIFIED_ACTIVE_CORE_LINEAGE`,
`THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED`, `THE_LEGACY_REASSERTION_OF_THE_FIELD`). Las cuatro que quedan son de
aprobación docente. En arquitectura le faltan dos cosas: un módulo de concesión enrutado y una autoridad viva.

**Y aun así no se activa hoy.** Con la magnitud actual, el relleno del núcleo **empeora mientras el paciente
mejora**: 4,7 → 4,8 → 5,4 s en el camino A con transfusión, contra 3,9 → 2,5 → 3,3 s de la sala. Es la **decisión
D5 de la etapa 3B**, que sigue abierta, y cuya causa raíz es la misma de D1: el gasto relativo del núcleo no
responde a los glóbulos. Activar la autoridad antes de resolver eso pondría en la pantalla del residente una
enseñanza al revés. El mapa lleva esa salvedad dentro y una prueba exige que esté.

## Lo que este mapa no establece

- Que activar un dominio sea clínicamente correcto: la magnitud es otra pregunta, y en perfusión está abierta.
- Que exista una revisión docente de ninguno de los nueve: **no existe**.
- Que registrar un dominio lo active: el registro es una condición, no la activación.
- Que las tres clases cuesten lo mismo: la de laboratorio necesita arquitectura nueva.

## El orden que se sigue de aquí

1. **La fisiología antes que la concesión** en perfusión: que el gasto responda a la transfusión (D1 y D5, que la
   propia decisión dice que deben resolverse juntas). Esa línea corre aparte.
2. **Los otros tres observables de sala** (FC, FR, consciencia) son registrables con el contrato actual, y cada uno
   tiene la misma pregunta de magnitud por delante.
3. **El laboratorio** necesita primero la ruta de escritura: es el trabajo de arquitectura que `gi_laboratory`
   estaba pidiendo sin que se viera.
4. **El estado interno** necesita otra forma de demostrar sustitución, porque no hay campo que medir: hay que medir
   que los campos dependientes cambian por el núcleo y no por el motor heredado.

## Procedencia

`test_gi_domain_registry_analysis.py` (sólo lectura) y `test_gi_domain_registry.py` (13 pruebas). El registro de
dominios se lee de `runtime_authority.AUTHORITY_DOMAINS` en cada llamada, no se declara a mano: si alguien registra
un dominio nuevo, la prueba que fija el registro se rompe, y eso es correcto.
