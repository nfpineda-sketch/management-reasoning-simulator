# El camino de un caso: de una competencia a un esqueleto, y la puerta del documento verificado

Estado: **implementado y probado**, en la rama de desarrollo. No genera casos, no escribe medicina y **ningún caso
nuevo existe**. Lo que ahora existe es el camino completo entre lo que ya había: la especificación determinista que
la capa curricular produce y el camino de estados que un caso debe recorrer.

Decisiones: `FD-CASE-01`, `FD-IM-02`, `FD-IM-03`. Módulos: `curricular_case_draft.py`,
`curricular_program.py` (un campo nuevo), `test_curricular_case_draft.py` (10 pruebas).

---

## 1. Lo que faltaba

`curricular_program.propose` dice **qué** tendría que poder mostrarse. `case_pipeline` dice **qué camino** debe
recorrer un caso. Entre las dos había un hueco: nadie podía ver la **forma** de lo que se le está pidiendo escribir
a un clínico, así que «escribe un caso para esta competencia» seguía siendo una petición abstracta.

## 2. El esqueleto: se arma, no se inventa

`curricular_case_draft.assemble` toma una especificación y devuelve el esqueleto de un caso: **todos** los campos
que los casos del catálogo tienen de verdad —leídos del catálogo, nunca escritos a mano—, con los que el
repositorio ya puede llenar, llenos, y **todos los demás marcados como pendientes de autoría clínica, con el motivo
al lado**.

Para la competencia `R1-05` de Urgencia, en el contexto de hemorragia digestiva, nivel 2:

| | Campos |
|---|---|
| **Llenos por el repositorio (3)** | `id` (el identificador con que se sigue la especificación), `engine` (la familia que la especificación nombra y las acciones definitivas que esa familia **ya** modela: `blood`, `consult`, `ppi`, con sus 2 variantes de hoy), `observable` (las 3 conductas que la competencia exige, cada una con el campo del registro en que aparecería) |
| **Pendientes de autoría clínica (9)** | `patient`, `presentation`, `history`, `history_source`, `examination`, `investigations`, `faculty`, `ecg_profile`, `visual_profile` |

Y dentro de `engine`, la **fisiología** también queda pendiente: qué curso sigue este paciente es una decisión
clínica, no una consecuencia de la competencia.

**Por qué no se rellena nada más.** Un esqueleto con una anamnesis que suene plausible sería peor que ningún
esqueleto, porque se leería como medicina que nadie escribió. Cada campo lleno lleva de dónde sale; cada campo
vacío, por qué lo está.

**Lo que el esqueleto declara que no es:** no es un caso, no es el borrador escrito por el paso de generación con
modelo de lenguaje, no es medicina, no lo puede cargar el simulador, y **armarlo no avanza ningún estado**.

## 3. La puerta: el estado del documento viaja dentro de la especificación

Antes, la especificación no llevaba el estado de su documento curricular. Sin ese campo, **una propuesta de un
currículo provisional es indistinguible de una verificada** en cuanto sale del módulo que la produjo. Ahora
`propose` incluye `document_state` y `program_id`, por la misma razón por la que el estado viaja dentro del marco
de lectura (FD-IM-03): quien reciba la especificación tiene que poder negarse sin volver a buscar el programa.

Medido, y probado por ruta:

| Programa | Estado del documento | ¿Entra al camino del caso? |
|---|---|---|
| **Medicina de Urgencia** | `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT` | **sí**, en el primer estado `SPECIFIED_FROM_A_COMPETENCY`, y no más allá |
| **Interna / Hospital Medicine** | `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` | **no**, con el motivo escrito, y tampoco cambiándole el estado por fuera |

Del esqueleto sí: un currículo provisional **puede** armar su esqueleto, porque un esqueleto no es un caso y no
avanza nada. Lo que no puede es entrar al camino que termina en «usable en desarrollo».

Y una vez dentro, el camino sigue bloqueado donde debe: `usable_with_residents` es **falso**, y el intento de
saltar del primer estado a la revisión curricular, o de declarar un borrador con origen `ai_proposal`, es un
rechazo.

## 4. Lo que sigue pendiente, sin cambios

1. **Obtener y verificar el documento oficial de Interna / Hospital Medicine.** Es el único paso que separa a ese
   programa de poder leer evidencia y de poder proponer casos. No se puede resolver desde aquí: exige la fuente
   oficial y una persona que la verifique.
2. **Las dos aprobaciones del marco de Urgencia** —lectura formativa e instrumento de evaluación— siguen siendo
   dos decisiones distintas y ninguna está concedida.
3. **Escribir un caso.** El paso de generación con modelo de lenguaje no está autorizado aquí, y la validación
   clínica va antes de que cualquier caso llegue a un residente.

## 5. Verificación

`test_curricular_case_draft.py`: 10 pruebas. Con `test_curricular_registry.py`, `test_curricular_program.py` y
`test_case_pipeline.py`: **30 pruebas, 0 fallas, 0 errores**, manifiesto conciliado.
