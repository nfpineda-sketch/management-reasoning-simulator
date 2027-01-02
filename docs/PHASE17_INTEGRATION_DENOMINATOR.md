# El denominador, resuelto · las ocho métricas de la integración fisiológica

**Rama:** `phase-17-integration-metrics`. **Tramo de deuda:** `(3300, 3349)`.
**Qué lo abre:** el **punto 6** del mandato de continuidad nocturna del 2027-01-01, que resuelve el denominador.

El denominador había sido fuente de confusión tres veces en una jornada: una cifra de progreso que según quién la
leyera era 3/17, 7/17, 0/17 o 3/24. El mandato lo resuelve quitando la cifra única: hay **ocho** métricas y se
mantienen **separadas**.

> «mantener **separados** los 17 campos de la sala · los 24 campos del encuentro · los mecanismos efectivamente
> sustituidos · los mecanismos heredados retirados · los adaptadores registrados · los certificados · las familias
> ejecutables sobre el núcleo · las familias íntegramente gobernadas. No contabilices interfaz, documentación,
> pruebas, mecanismos transitorios ni observables que nadie utiliza como integración fisiológica.»

## Las ocho, medidas

Medidas por `test_integration_metrics_analysis`, que **sólo lee** y reutiliza las mediciones que ya corren los
encuentros. Es un `test_*`, así que no mueve el censo de 370 módulos raíz. Ninguna cifra está copiada a mano:
la prueba exige que cada una traiga su procedencia.

| # | métrica | hoy | denominador y procedencia |
|---|---|---|---|
| 1 | campos de la **sala** gobernados por el núcleo | **0 / 17** | lo que el residente ve, medido sobre gi_bleed_57m, minuto 63 |
| 2 | campos del **encuentro** gobernados por el núcleo | **3 / 24** con la capa puesta | 19 en `observable` + 5 en `diagnostics`; el brazo heredado da 0 / 19 **por construcción** |
| 3 | mecanismos **efectivamente sustituidos** | **1** | sólo con las **seis** pruebas causales del punto 31 |
| 4 | mecanismos **heredados retirados** | **1** | la octava comprobación del punto 26, con el centinela |
| 5 | adaptadores **registrados** | **11** | inventario, y el punto 33 prohíbe contarlo como progreso |
| 6 | adaptadores **certificados** | **6** | el corredor certificado |
| 7 | familias **ejecutables** sobre el núcleo | **6** | corren el núcleo **sin autoridad** |
| 8 | familias **íntegramente gobernadas** | **0** | la condición de cierre del punto 35 |

## Lo que cada cifra NO es

* **El techo no es la cifra.** El `7 / 17` de la sala es cuántos campos
  **podría** expresar la vía de lectura si la fisiología estuviera transferida. La cifra efectiva es
  **0 / 17**, medida sobre un encuentro real. El punto 33 prohíbe contar una etiqueta sin
  gobernar su fuente, y confundir las dos fue uno de mis errores de la jornada.
* **El 0 del brazo heredado es 0 por construcción.** La medición directa usa el observable heredado, donde la capa
  de sustitución no está instalada. La cifra con la capa es **3 de 24** y se mide aparte, con los cuatro rompedores;
  aquí se **declara** en vez de recalcularse, porque ese archivo tarda unos 19 minutos.
* **Ejecutable en sombra no es gobernada.** Las 6 familias del corredor
  certificado corren el núcleo **sin autoridad**: lo que el residente ve lo sigue calculando el motor heredado.
* **Registrar un adaptador no es integración.** Punto 33, literal.
* **La sala y el encuentro no se contienen.** 7 campos que
  el motor escribe y la sala no nombra; 5 que la sala nombra y
  nunca viajan al observable. Sumarlos o usar uno por el otro inventa cobertura.

## La octava es la condición de cierre

El punto 35 dice que el objetivo mínimo es «la primera familia clínica íntegramente gobernada por el núcleo
fisiológico común, con sustitución demostrada y encuentros completos». Hoy la cifra es **0**. La más cercana es la
hemorragia digestiva, con **3 / 24** campos gobernados y
21 campos los gobierna el motor heredado.

Mientras esa cifra sea 0, una certificación verde no cierra nada. Es exactamente lo que el mandato dijo al abrir:
«la certificación técnica es un objetivo alcanzado, pero no constituye la condición de cierre del desarrollo».

## Límites

* **Ninguna de estas ocho cifras es validación clínica ni educativa.** Ninguna persona docente ha revisado nada.
* La cifra 2 con la capa puesta se **reutiliza**, no se recalcula: su procedencia es `test_engine_attribution`.
* Las cifras 3 y 4 son **1** cada una y corresponden al mismo dominio, la presión de GI: no son dos logros, son dos
  vistas del mismo, y por eso van separadas en vez de sumadas.

