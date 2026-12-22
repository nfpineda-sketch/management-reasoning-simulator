# La generación de casos candidatos sintéticos, de extremo a extremo y sin IA (2026-12-22)

**Estado: implementado y verificado experimentalmente. Un caso candidato sintético, no registrado en ninguna parte,
no validado clínicamente y no autorizado para residentes.** Rama `phase-4-curriculum`. Decisiones propuestas:
`FD-CURR4-08` a `FD-CURR4-14`. Arnés: `test_synthetic_case_generation_analysis.py`. Pruebas:
`test_synthetic_case_generation.py` (**29**, verdes con la vista previa de certificación). Deuda: `TD-363` a
`TD-366`.

Encargo docente del 2026-12-22, literal:

> «**Autorizo la generación de nuevos casos candidatos sintéticos y el desarrollo de su infraestructura, incluyendo
> narrativa, fisiología inicial, oportunidades clínicas y trayectorias alternativas.** No autorices automáticamente
> casos para residentes, no utilices datos sensibles y no incurras en gastos adicionales no aprobados.»

Y la prohibición que ya regía y sigue rigiendo: «**No diseñes casos cuya resolución dependa de una única secuencia
de respuestas predeterminadas.**»

---

## 1 · Qué cambia respecto de los ciclos anteriores

`curricular_program.propose` armaba la especificación y **se detenía**; `case_specification` medía la distancia a un
caso ejecutable; la capa de los planos medía si el motor soporta lo que el caso necesitaría. Los tres paraban en el
mismo sitio, y el motivo estaba escrito: escribir el caso «usa un modelo de lenguaje y no está autorizado». Esta
línea **escribe el caso** y **no usa ningún modelo**: la narrativa se **compone**, no se redacta.

«Sin IA» es una propiedad **medida**, no una promesa: `deterministic_and_free` recorre el AST del arnés y comprueba
que no importa ninguna biblioteca de cliente de modelos ni de red (la lista está en el propio arnés). **0 llamadas
de modelo, 0 llamadas de red, 0 gasto.**

## 2 · La compuerta: qué decisión autoriza esto, y qué no autoriza

Derivar un caso sintético exige **dos** cosas, y las dos se comprueban: la decisión de uso formativo de desarrollo
(`FD-CURR4-01`) y un documento **verificado**. Por eso los dos marcos provisionales quedan fuera —cada uno con la
excepción `NotAuthorized` que nombra su programa— y sólo Medicina de Urgencia entra.

La misma decisión dice qué **no** autoriza, y se mide: residentes **no**, lectura formativa de un encuentro **no**,
evaluación de competencia **no**.

## 3 · La narrativa: compuesta, con procedencia y sin una sola afirmación clínica nueva

Cada elemento de la narrativa es una de dos cosas, nunca las dos:

* **reusado literalmente** de un caso de la **misma familia** que las personas docentes ya revisaron, con el caso,
  la sección y el índice de donde sale —una prueba comprueba, frase por frase, que el texto es **idéntico** al del
  caso que dice—;
* **recompuesto por una plantilla** declarada en el arnés, que sólo toca **edad, sexo y pronombre**.

Del caso candidato: **17** elementos, **16** reusados literalmente y **1** recompuesto (la presentación). Reusa
material de **los dos** casos de la familia. Un elemento sin procedencia **hace fallar la construcción**.

La plantilla no adivina: una presentación cuya forma no reconoce se **rechaza** (`«A <edad>-year-old <man|woman>…»`)
en vez de inventar otra, y el control en la otra dirección comprueba que con la forma que sí reconoce recompone y
conserva el resto —incluido el cambio de `his daughter` a `her daughter` cuando el paciente cambia de sexo—.

### 3.1 · La coherencia de la composición: cinco compuertas, las cinco con mordida demostrada

Juntar material de dos casos puede producir un paciente que no puede existir. Las cinco maneras concretas en que
eso pasa **con el material real de esta familia** se comprueban antes de construir nada, y cada una se demuestra
rechazando una composición construida a propósito:

| compuerta | qué impide |
|---|---|
| **voz** | la historia de un caso la cuenta su hija y la del otro el paciente: mezclarlas cambiaría de narrador a media frase |
| **antecedentes** | que la narrativa nombre una enfermedad que el paciente no declara, o al revés |
| **pronombre** | que una frase reusada convierta al paciente en dos personas |
| **consciencia** | que el examen neurológico describa a un paciente somnoliento cuando la llegada declara alerta |
| **lateralidad** | que los crepitantes, la radiografía y el ecógrafo no coincidan en el lado |

**Hallazgo material.** Estas compuertas **acotan de verdad** lo que se puede componer: con dos casos revisados en la
familia y voces de narración distintas, el candidato puede diferir en el **paciente** y en la **llegada**, pero su
historia sale casi entera de un solo caso —el examen abdominal viene del otro, porque el examen es la voz de quien
explora—. Ampliar la variedad exige **más material revisado** o escribir frases nuevas, que es autoría clínica y no
composición (`TD-363`).

**Lo que esta capa no puede comprobar, dicho donde se lee:** que **cada** hallazgo reusado concuerde con **cada**
valor declarado de la llegada. Se comprueba el par que el material de esta familia demostró que hace falta —examen
neurológico contra estado mental— y el resto es lo que mira una revisión clínica. Esta capa no la sustituye
(`TD-364`).

## 4 · La fisiología inicial: dentro de la envolvente de la familia, nunca inventada

`arrival_envelope` mide, sobre el banco, qué valores muestran ya los casos de esa familia: mínimo, máximo y de qué
caso sale cada uno. Cada valor declarado dice si está **copiado** de un caso o **dentro del rango**, y uno fuera de
la envolvente **rechaza** la construcción con el rango en el mensaje.

Del caso candidato: **7** valores copiados y **13** dentro del rango —el candidato elige de verdad, y ninguna
elección sale de lo que la familia ya muestra—. Una configuración que **omita** un campo de la llegada se rechaza:
un valor por omisión sería un valor que nadie eligió. La compuerta se demuestra en las dos direcciones: rechaza
92 → 120 de sistólica y un estado mental que la familia no usa, y **no** rechaza el borde exacto de la envolvente.

## 5 · El caso: el constructor real, y marcado como sintético

El caso se construye con `clinical_cases._case`, que es lo que construye cada caso del banco: tiene la **misma**
forma, no una parecida. Lo que lo distingue es el bloque `synthetic`, que dice de sí mismo qué es —
`SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS`—, de qué competencia y bajo qué decisión se derivó, la
procedencia de su narrativa y de su fisiología, y que **no está registrado, no está validado clínicamente y no se
usa con residentes**.

**No está en ninguna parte que la aplicación pueda alcanzar**, y se mide: no está en `clinical_cases.FAMILIES`, no
es un candidato de revisión, no está en el banco de evaluación, y `variant_by_id` —la puerta por la que la
aplicación resuelve un identificador— **levanta** al pedírselo. El control en la otra dirección: la misma medición
encuentra `pneumonia_46f` como registrado. El caso es **determinista byte por byte** y lleva su huella
(`f59977bda44354b8…`).

Lo que el residente leería **no trae el diagnóstico**: una prueba comprueba que ni «pneumonia» ni «hypoperfusion»
aparecen en la presentación, la historia ni el examen, y que el diagnóstico está en el bloque docente, como en los
casos del banco.

El paciente **no es de nadie**: es una combinación de material ya publicado de este repositorio. No se usaron datos
sensibles de ninguna clase.

## 6 · Las oportunidades: derivadas de una competencia y **no** declaradas

De `R1-04` («anticipar y comprobar el efecto de una intervención») salen los **3** comportamientos que el encuentro
tendría que permitir mostrar, el campo del registro donde iría la evidencia de cada uno y el **mínimo de 2 turnos**
que el encuentro debe permitir —porque la evidencia de uno de ellos está en lo que el encuentro produjo—.

La declaración que el caso necesitaría se **propone** con los tres campos del vocabulario del repositorio
(`rationale`, `observable_component`, `expected_evidence`), tomados de las palabras de la propia competencia
(`component_observed`, `evidence_condition` del documento), y queda `PROPOSED_NOT_DECLARED`: **declarar una
oportunidad es una decisión docente, caso por caso**, y aquí no se toma ninguna. Que «propuesta» no es un adorno se
comprueba: el caso no está en el banco de evaluación, así que nada que lea oportunidades declaradas encuentra una.

## 7 · Las trayectorias alternativas: corridas de verdad

Cada manejo se escribe **como lo escribiría un residente** y pasa por el **lector real y congelado**, la tubería de
órdenes de la página y el **motor heredado**, que es la única autoridad en tiempo de ejecución
(`COMMON_CORE_RUNTIME_AUTHORITY = False`). Las clases de orden son **las que el lector leyó**, no etiquetas puestas
a mano.

Que el encuentro sintético corra con el mismo estado que uno real no se promete, se **demuestra**: la sustitución
del caso en el estado del encuentro, aplicada con el caso del **propio** encuentro, lo reproduce **byte por byte**
(`substitution_is_faithful`, `identical: true`). Si el generador real cambiara lo que deriva de un caso, esto
dejaría de cuadrar y una prueba lo diría.

| camino | órdenes, por turnos | categoría propuesta | final (PAS / FC / relleno) |
|---|---|---|---|
| **A** antibiótico y oxígeno, después volumen | `[antibiotics, oxygen]` → `[fluid]` | `REASONABLE` | 100 / 111 / 3,5 s |
| **B** oxígeno y volumen, después antibiótico | `[oxygen, fluid]` → `[antibiotics]` | `REASONABLE` | 103 / 109 / 3,2 s |
| **C** sólo oxígeno y esperar | `[oxygen]` → `[]` | `INCOMPLETE` | **91 / 116 / 4,2 s** |

**La prohibición del encargo, contestada con tres medidas y no con una frase:**

1. **hay más de una secuencia** — A y B dan las **mismas** órdenes en **orden distinto**, y eso se ve en la
   secuencia por turnos, no sólo en el conjunto;
2. **llegan al mismo sitio** — A y B se separan 3 mmHg de sistólica y 0,3 s de relleno, menos de lo que se separa
   la incompleta (9 mmHg y 0,7 s);
3. **el motor distingue** — C, sin volumen, **empeora** el relleno y la presión: si todo diera igual, la igualdad
   de A y B no probaría nada.

Un caso con menos de dos intervenciones definitivas se **rechaza** (`SingleSequenceRefused`), y el control
comprueba que con las tres que este caso declara no se rechaza.

**Lo que estas corridas no son.** No son el estado «corridas **y revisadas**» que la capa de los planos exige:
**ninguna persona docente las ha mirado**. La categoría propuesta de cada manejo es **autorada**, igual que la de
los diez caminos de la hemorragia digestiva: no es la del residente, no es la de la persona docente y no es un
puntaje. Lo que se esperaba de cada camino está escrito **antes** de haberlo corrido.

## 8 · Lo que esta línea no hizo

Sin IA en ninguna ruta, sin red y sin gasto. Sin registrar el caso en el banco, en los candidatos de revisión ni en
el banco de evaluación; sin declarar ninguna oportunidad; sin avanzar ninguna etapa de `case_pipeline`; sin
validación clínica; sin revisión docente de las trayectorias; sin aprobar ningún marco; sin conceder ninguna de las
seis etapas y **sin ningún instrumento de evaluación sumativa**; sin datos sensibles; sin tocar `clinical_core/`, el
lector, `family_parser.py`, `validation/`, los baselines ni ningún registro sellado de `docs/revision/`; sin
cambiar `clinical_cases.py` ni ninguna pantalla; sin puntaje; sin iniciar el piloto; `COMMON_CORE_RUNTIME_AUTHORITY`
sigue en `False` y **ningún caso de aquí llega a ningún residente**.
