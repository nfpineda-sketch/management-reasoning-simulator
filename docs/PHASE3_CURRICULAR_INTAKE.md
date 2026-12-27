# La entrada de un currículo oficial verificado, como datos

**Fecha:** 2026-12-20 · **Estado:** implementado y probado; **ninguna especialidad nueva entregada**.

## 1. El problema

Declarar una especialidad nueva ya costaba «una declaración» (FD-CT-23), pero esa declaración era **código**.
`curricular_registry.internal_hospital_medicine()` trae una muestra provisional escrita a mano, y convertirla en una
fuente verificada exigía **editar un módulo**. Quien verifica un documento oficial —abre el PDF, confirma la versión
de la portada, anota la convención de páginas y la página de cada competencia— no es quien edita módulos.

Mientras eso fuera así, la línea de Interna / Hospital Medicine quedaba bloqueada **por la forma de entrega**, no
por la falta de información: los cinco documentos candidatos están recopilados desde el 2026-12-19
(`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md`) y lo único que falta de los cinco es exactamente lo mismo —quién lo
verificó, cuándo, y la convención de páginas—.

## 2. Qué se hizo

`curricular_intake.py`: la verificación entra por un **archivo de datos** que la persona llena y que el módulo
**acepta o rechaza, nunca completa**.

**La puerta**, y es lo único que importa. Un documento no se verifica a sí mismo:

1. están los ocho campos que `curricular_program.declare_document` exige;
2. ninguno de los **tres campos de la verificación** —`verified_by`, `verified_on`, `page_convention`— es un
   **marcador de posición**: «(a completar)», «nadie», «pendiente», «TBD», «no verificado», «(to be supplied)»,
   «n/a» y las demás formas con que este repositorio dice «todavía no» se rechazan **por texto**;
3. `verified_on` es una fecha ISO y **no está en el futuro**: nadie verificó mañana;
4. cada competencia trae código, etiqueta, dónde está en el documento y al menos un comportamiento observable **con
   las palabras del documento** y su propia localización.

Una entrada que no pasa la puerta **no se corrige**: se rechaza con el motivo y la especialidad sigue sin fuente.
Una entrada que se declara a sí misma `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` se acepta con los marcadores
puestos y entonces **no puede leer la evidencia de ningún encuentro**, que es la regla que ya regía.

**Lo que la entrada no puede hacer.** No reemplaza un programa que el repositorio declara en código: el currículo de
referencia de Urgencia no es algo que un archivo en un directorio pueda sobrescribir. `curricular_registry.intake()`
lo dice en vez de hacerlo en silencio: la entrada se leyó, pasó la puerta, y aun así se **ignora**.

## 3. Cómo se entrega

Un archivo JSON por programa en `curricular_intake/` (o donde apunte `MRS_CURRICULAR_INTAKE_DIR`). El directorio
**no existe** hasta que alguien entregue el primero, y que no exista no es un error: significa que nadie entregó
nada, que no es lo mismo.

```json
{
  "program_id": "INTERNAL_HOSPITAL_MEDICINE",
  "document_state": "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT",
  "document": {
    "organization": "ACGME",
    "document": "Internal Medicine Milestones 2.0",
    "version": "…la de la PORTADA, no la del nombre del archivo…",
    "url": "…",
    "verified_on": "AAAA-MM-DD",
    "verified_by": "…quién lo abrió…",
    "specialty": "internal_hospital_medicine",
    "page_convention": "…numeración impresa del PDF, 1-based, etc.…"
  },
  "competencies": [
    {"code": "PC-2", "label": "…la etiqueta del documento…", "locator": "p. 7", "training_year": 2,
     "behaviors": [{"behavior": "…el comportamiento, en las palabras del documento…", "locator": "p. 7, nivel 3"}]}
  ]
}
```

La propuesta de mapeo al revés de `docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` §3 sigue siendo la guía de qué
competencia escribir enfrente de cada cosa que el simulador registra: este archivo es el formato, no el contenido.

## 4. Verificación

| Archivo | Pruebas | Resultado |
|---|---|---|
| `test_curricular_intake.py` | 42 | pasan |
| regresión curricular (`registry`, `program`, `sources`, `behaviors`, `case_draft`) | 35 | pasan |
| **total** | **77** | **77 pasan, 0 fallas** |

Las 27 combinaciones de marcador de posición × campo de verificación están parametrizadas: cada forma de «todavía
no», en cada uno de los tres campos, cierra la puerta.

## 5. Lo que esto NO hace

- **No verifica ningún documento.** Ni los cinco candidatos de Interna / Hospital Medicine ni ningún otro. Eso lo
  hace una persona con el PDF delante, y sigue pendiente.
- **No entrega ninguna especialidad nueva.** El directorio está vacío —no existe— y el registro sigue dando
  exactamente sus dos programas declarados en código.
- **No aprueba nada.** Pasar la puerta no aprueba ninguna competencia como criterio de evaluación y no hace al
  simulador capaz de observarla. La lectura formativa y el instrumento de evaluación siguen siendo **dos decisiones
  docentes distintas**, ninguna concedida.
- **No escribe, no ejecuta y no persiste.** El archivo es datos: se lee, nunca se ejecuta; leerlo no deja rastro.
- No cambia ninguna pantalla, ninguna fisiología ni ninguna autoridad.

## 6. Decisión docente pendiente

**Cuál de los cinco documentos de Interna / Hospital Medicine se verifica, y quién lo hace.** El formato ya no es el
obstáculo: lo que falta es que alguien abra uno de los cinco PDF, confirme la versión de la portada y la convención
de páginas, y escriba la localización de cada competencia. Mientras tanto el programa de esa especialidad sigue
siendo `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` y no puede leer la evidencia de ningún encuentro real.
