# Fase 3 · La distancia entre el núcleo experimental y el simulador de los residentes (2026-12-22)

**Estado: medición.** Nada integrado, nada encendido, ninguna compuerta cruzada. Reducir una distancia exige medirla
primero, y nadie la había medido.

Encargo: «Quiero que continúes **reduciendo la distancia** entre el núcleo fisiológico experimental y el simulador
que utilizarán finalmente los residentes», integrando ocho cosas, «respetando las compuertas existentes y
manteniéndose claramente diferenciada de una capacidad validada para uso educativo».

## 1 · Cómo se mide

Por AST y no por impresión. Para cada pieza: desde qué **pantallas reales** —`app.py`, los portales, las páginas y
las interfaces docentes, 21 en total— se la alcanza siguiendo los imports de raíz en raíz, contando también el
import dinámico con literal, porque leer un módulo por `import_module` es leerlo igual. Los arneses con prefijo
`test_` **no** son pantallas, y es deliberado: son justo los que llevan las mediciones de desarrollo, y si contaran,
cualquier arnés haría parecer que la pieza «ya está en la aplicación».

## 2 · Las ocho piezas, hoy

| pieza | ¿llega a una pantalla? | desde cuántas | compuertas que nombra |
|---|---|---|---|
| `fisiologia_certificada` | sí | 1 de 21 | `COMMON_CORE_RUNTIME_AUTHORITY`, `core_lineage_ok` |
| `intervenciones_disponibles` | sí | 13 de 21 | — |
| `captura_del_razonamiento` | sí | 13 de 21 | — |
| `evolucion_del_paciente` | sí | 13 de 21 | — |
| `management_trace` | sí | 13 de 21 | `may_read_evidence` |
| `retroalimentacion_formativa` | sí | 13 de 21 | `may_read_evidence` |
| `objetivos_curriculares` | sí | 13 de 21 | `may_read_evidence`, `may_be_read_formatively`, `may_assess_competence` |
| `generacion_de_casos` | **no** | 0 de 21 | `may_read_evidence` |

**7 de 8 llegan**, y la distancia está concentrada en **dos** sitios, no repartida:

- **La fisiología certificada alcanza una sola pantalla** de 21, mientras que las intervenciones, la captura del
  razonamiento, la evolución del paciente, el Trace, la retroalimentación y los objetivos curriculares alcanzan
  trece cada una. El núcleo experimental es, medido, **la pieza más lejana de la aplicación**, y por eso es donde
  está la distancia de la que habla el encargo.
- **La generación de casos no llega a ninguna**, y hoy eso es **coherente y no un defecto**: ningún estado de su
  proceso habilita el uso con residentes, así que no tendría qué hacer en una pantalla.

## 3 · Las compuertas que separan cada etapa de la siguiente

| compuerta | qué exige para abrirse |
|---|---|
| `COMMON_CORE_RUNTIME_AUTHORITY` | una decisión docente que hoy no está dada; la bandera vive en `runtime_shadow.py` y está en False |
| `core_lineage_ok` | que el núcleo activo sea un miembro CERTIFICADO del linaje; hoy la Enmienda 5 es CANDIDATE |
| `may_read_evidence` | que el documento oficial del programa esté verificado y firmado; Interna/Hospital Medicine no lo está |
| `may_be_read_formatively` | la primera de las dos aprobaciones del marco; ninguna concedida |
| `may_assess_competence` | la segunda, que NO se sigue de la primera; ninguna concedida |
| `MRS_PHASE3_GI_PILOT` | la configuración del piloto, apagada por omisión; el piloto sigue pospuesto |

## 4 · Lo que esta medición NO dice

- **Llegar a una pantalla no es estar validado para uso educativo.** Son dos cosas distintas y el encargo pide
  expresamente que sigan distinguiéndose; una prueba comprueba que el propio informe lo dice.
- **No llegar no es un defecto**: dice dónde está la pieza, no si debe cruzar su compuerta.
- No mide calidad clínica, ni si lo que llega a esas trece pantallas está bien, ni cuánto falta en líneas de código.
  Mide alcance y compuertas, que es lo que hacía falta para saber por dónde se reduce la distancia.
