# Fase 3 · Registro del paquete de revisión docente de los dos casos

**Fecha:** 2026-12-22 · **Rama:** `phase-3-faculty-case-package`, desde `d5a9f11`
(`phase-2-amendment-5-common-mechanisms`) · **Filas propuestas:** FD-PACK-01 a FD-PACK-10 · **Deuda:** `TD-225` a
`TD-227`

El **paquete** es `docs/PHASE3_FACULTY_CASE_PACKAGE.md`: dos páginas, una por caso, en el lenguaje de la clínica.
Este archivo es su **registro**: qué se construyó, con qué, qué se midió al construirlo y qué quedó fuera. Quien
sólo va a leer los casos y decidir no necesita este archivo.

Continúa FD-E2E-01 a 13 (`docs/PHASE3_COMPETENCY_E2E_CHAIN.md`). **Ninguna pieza nueva de fisiología ni de
currículo.** No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no genera ningún caso, no
llega a ninguna pantalla y no amplía ninguna autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se
tocaron `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado de `docs/revision/`.

## 1 · Qué se construyó, y por qué es ejecutable y no un texto

El encargo pedía una presentación. Un texto escrito a mano habría cumplido la letra y se habría desprendido de la
medición en el primer cambio. Así que el paquete es **derivado**: `test_faculty_case_package.py` lo arma a partir
de la cadena ya medida y de los cursos que juega, y `test_phase3_faculty_case_package.py` lo ata de tres maneras.

| Atadura | Qué impide | Cómo falla |
|---|---|---|
| El documento publicado es, byte por byte, `render_all()` | que el texto y la medición se separen | la prueba dice qué medición cambió y pide regenerar |
| La **huella de lo medido** está fijada, por caso | que una medición cambie sin que nadie se entere | la huella no coincide; no la mueve un commit, sólo una medición |
| Los diccionarios de idioma se comprueban por **cobertura** | que un dato salga con su nombre técnico | `PackageError`: «la clase de orden `norepinephrine` no tiene palabra en español» |

La tercera mordió de verdad mientras se construía: al añadir el curso F de la hemorragia, el paquete **se negó a
generarse** hasta que la noradrenalina tuvo nombre clínico. Es el comportamiento que se buscaba.

## 2 · Las siete secciones y de dónde sale cada una

| Sección | De dónde sale |
|---|---|
| 1 · Presentación inicial | el relato y el motivo que el **banco** declara del caso, citados sin traducir, y el arribo **que el motor produjo** (no el del banco) |
| 2 · Competencias y comportamientos observables | `curricular_registry` y `curricular_behaviors`, en las palabras del currículo, con el lugar del registro dicho en castellano llano |
| 3 · Oportunidades clínicas declaradas | `evaluation_basis.freeze` + `observation_opportunities.resolve`, **en las dos lecturas**: con la declaración del candidato abre; contra la declaración que el caso del banco lleva de verdad, no abre |
| 4 · Trayectorias alternativas | cinco cursos en el edema y **seis** en la hemorragia, **todos jugados** |
| 5 · Decisiones que el caso ofrece la oportunidad de observar | las dos frases que el propio candidato declara, con tres avisos y **ninguna orden** |
| 6 · Respuesta fisiológica | el motor heredado, turno a turno, con el contraste y la condición única que cierra el núcleo común |
| 7 · Evidencia capturada | `curricular_behaviors.read`, con un ejemplo citado por comportamiento y el control del residente callado |

Cada página ocupa **57 y 59 líneas** (1 315 y 1 476 palabras), y una prueba lo fija: el presupuesto es de 60 líneas
y 1 600 palabras por página, y ninguna tabla pasa de doce filas. Las **seis faltas** se dicen **una vez** y no dos,
porque ninguna de ellas es de un caso en particular; si algún día dejaran de ser las mismas, la sección compartida
**se niega** a generarse en vez de mentir, y una prueba lo comprueba.

## 3 · La sección 5, que era la delicada

El encargo avisaba: una lista de decisiones esperables puede leerse como una pauta de respuesta correcta. Lo que se
hizo:

- la sección **no se llama** «decisiones esperables»: se llama **«decisiones que el caso ofrece la oportunidad de
  observar»**;
- no lleva **ninguna** de las órdenes que se jugaron. Una prueba lo comprueba clase por clase y palabra por
  palabra: la lista de lo ordenado vive en la sección 4, donde es una medición, y no donde podría leerse como lo
  que había que hacer;
- lleva **tres avisos**, dentro del propio paquete y en el documento, no sólo en la estructura: que no son
  respuestas que se esperen; que no son criterios de aprobación y que aquí no se señala ninguna respuesta por
  encima de otra; y que **la ausencia de una no es desempeño insuficiente**, porque puede ser que el caso no la
  ofreciera o que el registro no la recogiera;
- y dice, en el propio documento, que **qué hacer con esta sección —usarla, reescribirla o quitarla— es una
  decisión docente**: el paquete la presenta con sus avisos y no la convierte en instrumento.

Además, lo que el paquete dice de un **comportamiento** sale siempre de una **tabla cerrada de cuatro frases**, una
por estado. Es una garantía estructural y no léxica: ninguna frase libre puede colarse como veredicto. Y cada
mención de una palabra de juicio en todo el módulo está **fijada una por una** —son siete y **todas son
negaciones**—, de modo que una afirmativa nueva hace fallar la prueba en vez de pasar inadvertida.

## 4 · «Trayectorias alternativas»: lo jugado y lo que no está construido

El encargo decía: no las inventes. Ninguna está descrita sin jugarse. Son **once** cursos en total, todos con sus
órdenes ejecutadas, su reloj movido y **cero** limitaciones del simulador:

- **Edema** (cinco): las dos intervenciones juntas; esperar y volver a mirar; cada una sola; y el diurético, que es
  la tercera acción que la familia modela.
- **Hemorragia** (seis): cristaloide y sangre; esperar; cada uno solo; el inhibidor de la bomba de protones; y un
  **sexto** que se construyó a propósito, porque era barato y salía de lo ya certificado.

Y lo que **no** está construido se declara en el propio paquete: ningún curso de varios turnos distinto del medido,
ninguna combinación distinta de las acciones, y **ninguno que llegue al control definitivo de la causa**.

## 5 · Hallazgos materiales

### 5.1 · El curso que faltaba era el que la propia competencia describe

La frase que `CC-R2-01-GI-BLEED` declara como la decisión que el encuentro obliga a tomar habla de «una hemorragia
en la que un vasopresor sube la presión arterial mientras la frecuencia cardíaca y el relleno capilar no la
siguen». **Ninguno** de los cinco cursos iniciales producía esa situación. Se comprobó si el motor heredado
ejecutaba una orden de noradrenalina en esta familia: la ejecuta. El curso F la da, y el resultado es exactamente
el patrón descrito — la sistólica sube de 88 a 98 mmHg, la frecuencia **sube** de 124 a 125 /min y el relleno
**sube** de 5 a 5,2 s.

El paquete lo dice como medición y no como enseñanza: «la situación que esa frase describe aparece en el curso F;
dónde aparece es una medición; qué hacer en ella no sale de este paquete». Y lo dice **derivado**, no afirmado: una
función mide, curso por curso, dónde la presión sube sin que la frecuencia ni el relleno la sigan, y el control es
el curso A, que sube la presión **y** acorta el relleno, y por eso no entra en la lista.

### 5.2 · Ese vasopresor lo ejecuta el motor heredado, sin autoridad y sin concesión

La noradrenalina **no** está entre las acciones definitivas que la familia de la hemorragia declara
(`blood`, `ppi`, `consult`), y el motor heredado la ejecuta igualmente. El paquete lo nombra como lo que es. Dicho
de otro modo: la misma orden tiene hoy **dos** proveedores según la configuración —el motor heredado, sin concesión
ni instantánea, y la autoridad viva de desarrollo, que sí las exige— y sólo el segundo está certificado. En esta
rama el segundo está cerrado (§5.3), así que el curso F es del primero. Nada se habilitó para medirlo: `play()` no
pone ninguna bandera en el proceso y una prueba de la línea anterior lo comprueba. Queda como `TD-227`.

### 5.3 · La respuesta sigue siendo la del motor heredado, por una condición y nada más

Sin cambios desde FD-E2E-10, y medido otra vez aquí: de las **diez** condiciones que abrirían la vía de desarrollo
del núcleo común en la hemorragia se cumplen **nueve**, y falla **una sola** —el linaje del núcleo activo, que hoy
es una enmienda candidata—. Al edema no se le hace esa pregunta, porque esa vía sólo alcanza los dos casos de
hemorragia digestiva, y el paquete lo dice así en vez de callarlo. `TD-206`.

### 5.4 · La acción dirigida a la causa no muestra nada en el horizonte del encuentro

Medido en las **dos** familias, y es lo que un lector docente necesita saber antes de decidir si el caso puede
mostrar «anticipar y comprobar el efecto de una intervención»:

- en el edema, el **diurético** solo deja la misma lectura de la sala a los diez minutos que **no hacer nada** —la
  saturación baja de 81 a 80 %, la frecuencia respiratoria sube de 38 a 39 /min y la consciencia pasa de alerta a
  somnoliento en los dos cursos—, y **doblar la dosis tampoco cambia nada** (medido como control de la huella);
- en la hemorragia, el **inhibidor de la bomba de protones** solo deja también la misma lectura que esperar.

No es una afirmación clínica sobre esos fármacos: es una propiedad de lo que este simulador modela **a ese
horizonte**. Un residente que enuncie una expectativa sobre el efecto del diurético a diez minutos no podrá
compararla con nada, y eso es exactamente lo que la competencia R1-04 pide observar. Queda como `TD-226`, abierto a
decisión docente.

### 5.5 · Lo que el paquete decidió **no** leer del caso

`faculty.diagnosis`, `faculty.management_focus` y `faculty.discriminating_findings` son campos autorados que los
dos casos llevan. El paquete **no los lee**, lo dice en su apéndice, y una prueba comprueba que su texto no aparece
en el documento —y que los campos existen, para que la prueba signifique algo—. Poner el «foco de manejo» autorado
al lado de «las decisiones que el caso ofrece observar» es exactamente la confusión que este paquete existe para no
cometer.

## 6 · Lo que esta línea no hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad ni tocar ninguna
concesión o instantánea; **sin aprobar ningún marco** —y una prueba comprueba que sigue en `NOT_APPROVED` después
de todo esto—; **sin declarar ninguna oportunidad** y sin firmar nada; sin generar ningún caso ni añadirlo al
banco; sin llamar a ningún modelo; sin puntaje, ranking ni tabla de posiciones; sin cambiar lo que ve el residente
ni llegar a ninguna pantalla; sin iniciar el piloto; sin PR, merge ni despliegue.

**El paquete es un documento, no una pantalla.** TD-46 rige los textos que llegan a una pantalla; ninguno de éstos
llega. Si algún día el paquete se muestra dentro de la aplicación, hacen falta la aprobación docente del texto y
una decisión sobre las citas en inglés (`TD-225`).

## 7 · Dónde está

- `docs/PHASE3_FACULTY_CASE_PACKAGE.md` — **el paquete**: las dos páginas y el apéndice técnico. Generado, nunca
  editado a mano (`python3 test_faculty_case_package.py` lo reescribe).
- `test_faculty_case_package.py` — el generador: los cursos, las siete secciones, los diccionarios de idioma con
  su cobertura, la huella de lo medido y el renderizador.
- `test_phase3_faculty_case_package.py` — **31** pruebas deterministas, sin IA, cada aserción con su control
  negativo.

Los dos módulos se llaman `test_*` a propósito, por lo mismo que los de la cadena: las dos guardas que cuentan los
módulos raíz de la aplicación excluyen ese prefijo. Medido: `application_modules()` sigue contando **350** en esta
rama y ninguno de los dos entra. Ninguno importa nada de `clinical_core`, y ningún módulo de la aplicación los
importa a ellos.
