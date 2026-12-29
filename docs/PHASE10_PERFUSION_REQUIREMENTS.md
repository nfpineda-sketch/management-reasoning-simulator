# Fase 10 · El dominio de autoridad parametrizado, el destino del laboratorio, el aislamiento del turno y lo que falta

**Rama:** `phase-10-perfusion-requirements` (desde `clinical-encounter-v0.13`, `2d8292c`) · **2026-12-29**
**Decisiones que ejecuta:** TR-3 (implementación completa del cableado de la concesión de perfusión), TR-4
(neutralidad transitoria de la compuerta de consciencia), la re-aserción por minuto comprometido y el aislamiento de
autoridades dentro de la transacción del turno, `TD-652`, `GI-D5`/`TD-670` y `TD-673`.
**Lo que NO cambia:** `COMMON_CORE_RUNTIME_AUTHORITY = False`. La concesión de perfusión sigue `PREPARED`, con sus
ocho condiciones `satisfied: False` y `permits()` devolviendo `False` siempre. El piloto sigue pospuesto.
`clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines, las instantáneas, las concesiones
vivas y todos los registros sellados de `docs/revision/` están **intactos**, comprobado por `git diff`.

---

## 1. El dominio de autoridad, parametrizado (`TD-652`)

`TD-652` decía: «la compuerta clava el dominio de presión en el código (`tuple(domain) == AUTHORITY_DOMAIN`), así que
ningún otro dominio puede pasar por ella **aunque todo lo demás esté listo**; la recomendación es leer el dominio de
la concesión registrada y conservar la constante como valor por omisión».

Eso es exactamente lo que se hizo, y nada más:

| Antes | Ahora |
|---|---|
| `"authority_domain": coherent and tuple(domain) == AUTHORITY_DOMAIN` | `"authority_domain": coherent and admissible` |
| El dominio admisible era **uno**, escrito en la condición | Un **registro** (`AUTHORITY_DOMAINS`) con dos entradas: `pressure` (viva) y `perfusion` (no viva) |
| — | `AUTHORITY_DOMAIN` sigue siendo el **valor por omisión** de la firma de cada función pública del dominio |

Lo que el registro declara por dominio: sus campos propios, sus etiquetas derivadas en pantalla, sus derivaciones
ocultas, los campos de estado que su escritura protege, el identificador de su concesión, si su módulo de concesión
está enrutado y si está viva.

**Admitir un dominio no activa nada.** Medido con la configuración más favorable que una corrida podría producir:

```
gate(..., domain=("crt",))  ->  authority_domain      True     (TD-652 cerrado)
                                explicit_development_grant  False
                                granted               False
reasons: NO_DOMAIN_ADAPTER_IS_REGISTERED_FOR_THIS_AUTHORITY_DOMAIN: perfusion
         NO_GRANT_MODULE_IS_ROUTED_FOR_THIS_AUTHORITY_DOMAIN: GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V1
```

Y con el adaptador real registrado, la compuerta se niega por la **concesión de este dominio**, nunca por la de la
presión ni la de la norepinefrina: ese `silent_fallback_to_the_pressure_grant` es justo lo que la propia concesión
declara prohibido, y una prueba comprueba que la negativa nombra `PERFUSION_GRANT` y no `PRESSURE` ni
`NOREPINEPHRINE`.

**Controles negativos, de uno en uno** (`test_perfusion_authority_domain.py::test_a3`, ocho casos parametrizados,
cada uno con el control positivo al lado):

| Dominio pedido | Negativa |
|---|---|
| `("sbp",)`, `("sbp","dbp")`, `("hr",)`, `("crt","hr")` | `THE_AUTHORITY_GATE_ADMITS_NO_SUCH_DOMAIN` |
| `()` | `AN_AUTHORITY_DOMAIN_CANNOT_BE_EMPTY` |
| `("crt","extremities")`, `("crt","peripheral_perfusion")` | `A_DERIVED_DISPLAY_LABEL_IS_NEVER_AN_OWNED_FIELD_OF_A_DOMAIN` |
| `("sbp","dbp","map","crt")` | `AN_AUTHORITY_DOMAIN_MAY_NOT_MIX_THE_FIELDS_OF_TWO_REGISTERED_DOMAINS` |

`domain_is_coherent` **no se endureció**: `test_physiology_decisions.py::test_g4` exige que
`("sbp","dbp","map","respiratory_rate")` siga siendo coherente, y lo sigue siendo. La admisibilidad es una función
**aparte** que la compuerta combina (`coherent and admissible`), de modo que la guarda ajena no se relajó ni se movió.

### La ranura del adaptador, y por qué existe

`test_perfusion_grant.py::test_e1` prohíbe que **ningún** módulo raíz nombre `perfusion_view.grant` ni
`perfusion_view.wiring`. Esa guarda **no se relajó y no se evadió** con concatenación de cadenas: `runtime_authority`
declara una **ranura** que un arnés `test_*` llena (`register_domain_adapter`), y el estado por omisión —vacío— se
niega por dos nombres. Medido por AST: **ningún** módulo raíz llama a `register_domain_adapter`, y ninguno nombra
`perfusion_authority`.

El registro de un adaptador rechaza, cada una por su nombre: un dominio que el registro no conoce, el dominio de la
presión (que lo escribe este mismo módulo), un adaptador que declara otro `DOMAIN_ID` y uno que declara otro
`GRANT_ID`.

### El aislamiento lo midió, y el camino se cortó

Hallazgo material de esta etapa, encontrado por la guarda obligatoria y **no** por lectura: el adaptador se escribió
primero dentro de `perfusion_view/`, y `test_shadow_core_isolation` cayó. La razón, medida: esa guarda trata **un
paquete como un solo nodo** cuyas aristas son la unión de las de todos sus archivos, y la aplicación importa
`perfusion_view`; un módulo ahí dentro que importara `runtime_authority` abría un camino del tiempo de ejecución
hacia el núcleo **fuera de los dos cruces declarados**. Es exactamente el defecto que `TD-446` midió para el paquete
curricular.

Se reparó como se reparó aquél: **cortando el camino**, no relajando la guarda. El adaptador vive en
`perfusion_authority/`, un paquete que **ninguna** raíz importa; las aristas van de ahí **hacia** `perfusion_view` y
nunca al revés, así que `perfusion_view` conserva sus aristas de antes. El paquete queda **declarado** de sólo
desarrollo, como `phase5_families` y `phase6_mechanisms`, y la exención la **cubre la misma barrera**: una prueba
comprueba que nada fuera del conjunto lo importa y que no es alcanzable desde ninguna raíz del tiempo de ejecución.

Dos cambios acompañan a esa declaración, y los dos se dicen aquí porque tocan guardas:

* el barrido del **segundo** cruce declarado (`runtime_authority`) excluye ahora los paquetes de sólo desarrollo,
  **igual que ya hacía el del primero** (`runtime_shadow`). La asimetría era un descuido: cuando el conjunto se
  declaró, el primer barrido se actualizó y éste no. Lo que la prueba defiende —que **de la aplicación** sólo
  `app.py` cruza— no se tocó;
* la lectura de lo que falta **dejó de leer el arnés de evidencia**. En su lugar `runtime_authority.lineage_verdict()`
  publica el veredicto que la condición `phase2_digest` de la compuerta ya evalúa. Así la lectura no necesita ser
  una excepción más a la guarda unidireccional del arnés, que sigue intacta: sus lectores siguen siendo cero.

---

## 2. El sitio de escritura del laboratorio (`GI-D5`, `TD-670`)

`TD-670`: «cinco de los nueve dominios de la hemorragia digestiva no tienen dónde ser escritos», entre ellos los dos
**más baratos** de todo el censo —hemoglobina (7 sitios) y lactato (10)—, porque el único mecanismo de escritura que
existe escribe `state["observable"]` y el laboratorio no está ahí: `family_engine::_diagnostic` lo recalcula **a
pedido**. `GI-D5` ofrecía tres caminos y recomendaba **(a)**, un sitio paralelo. Eso es `laboratory_site/`.

Las cuatro propiedades, cada una medida sobre el estado real de los dos pacientes de GI:

1. **Paralelo** — la escritura mueve **una** clave de primer nivel (`common_laboratory`) y ninguna otra;
   `observable`, `hidden`, `family_state`, `treatments` y `diagnostics` quedan byte a byte iguales. Y el laboratorio
   heredado sigue respondiendo lo mismo: se pide el examen de verdad y devuelve su número, no el de la región.
2. **Reversible** — `without_the_site()` devuelve un estado **idéntico** al de antes, comparado por serialización
   canónica; es idempotente y una segunda escritura reemplaza la región en vez de acumularla.
3. **Sin sucesión** — ningún módulo sellado editado, ningún registro emitido, comprobado por `git diff` contra el
   commit base y por `git status docs/revision`.
4. **Un destino no es una autoridad** — `authority_problems()` devuelve **cinco** motivos y hoy **nunca está vacía**;
   `grants_authority_over(...)` es **siempre** `False`, y la propia región lleva dentro `is_the_patients_value:
   False` con sus cinco motivos.

Los cinco motivos, **medidos** y no declarados: la bandera de autoridad sigue en `False`; **ninguna** de las tres
concesiones registradas nombra un campo de laboratorio (comprobado sobre su `DOMAIN` y sobre su texto); **ningún**
módulo del árbol importa el paquete ni nombra la clave (AST sobre raíz y paquetes); `family_engine::_diagnostic`
sigue siendo quien escribe los dos campos y no lee la región; y las cuatro decisiones clínicas siguen abiertas.

**Dos dominios reciben destino, no tres.** `GI-D5` nombra tres dominios de laboratorio; el ácido-base **no** está
aquí, y se dice por qué: `TD-671` midió que no existe en ninguno de los dos motores —el heredado devuelve el gas que
el caso declara, idéntico en 117 lecturas, y el núcleo se niega—. Un destino para un valor que nadie calcula contaría
como un dominio resuelto sin que nada cambiara para el paciente, que es lo que el mandato prohíbe al medir la
integración.

---

## 3. La re-aserción por minuto comprometido y el aislamiento dentro de la transacción

**La re-aserción es genérica.** Antes estaba escrita en presión: leía `pressure_point` y comprobaba la contención
contra el literal `{"sbp","dbp","map"}`. Ahora lee el punto del **dominio que el sitio lleva**
(`domain_point(..., self.domain)`) y despacha por el registro: la presión corre **el mismo código, verbatim**, y un
dominio registrado que no sea la presión lo construye su adaptador. Sin adaptador **no hay re-aserción**: devuelve
`None`.

**La equivalencia está probada.** Sobre una batería de doce pares de estados —dentro del dominio, fuera de él, fuera
del observable, identidad canónica y `NaN`—, `write_containment_problems(before, after, AUTHORITY_DOMAIN)` vacía es
**exactamente** equivalente a la regla literal que sustituye, par por par. No es más laxa ni más estricta para la
presión: es la misma dicha con datos.

**El aislamiento corre dentro de la transacción.** La transacción recibe ahora el estado **previo al turno** y los
**minutos que cruzó**; en el `commit`, para un dominio registrado que no sea la presión, el adaptador completa la
escritura —el número, sus dos etiquetas, sus dos derivaciones ocultas y la compuerta de consciencia **restaurada**— y
el commit **aborta** si la restauración no se puede calcular, en vez de dejar un estado a medio aislar. La presión no
registra adaptador y para ella esto es un no-op, byte por byte.

**Y el aislamiento sólo puede restaurar, medido.** Quien escribe no es quien juzga: después de la escritura la
transacción recalcula el paso heredado desde el estado previo al turno y compara campo por campo; un estado que la
trayectoria heredada no habría producido **aborta el commit** (`GATE_NEUTRALITY_RESTORATION` +
`THE_WRITE_LEFT_THE_MENTAL_STATUS_GATE_SOMEWHERE_THE_LEGACY_TRAJECTORY_WOULD_NOT`). Un adaptador que no sepa
juzgarse a sí mismo **no escribe**. Dos hallazgos de esta medición, ya reparados: la restauración creaba la clave
`mental_recovered` que el motor no crea, y la convertía de ausente a `False`; ahora **sólo pone lo que el motor
pondría**, comprobado avanzando un minuto real del motor y comparando.

La aritmética de la compuerta se **lee** del motor (`family_engine.MENTAL_RECOVERY`), no se copia: el retraso de 30
minutos no está escrito en la capa nueva. Un turno que cruzó **más de un minuto** falla cerrado: la restauración
necesitaría el relleno heredado de cada minuto, y inventarlo sería elegir.

### El mecanismo de destino (punto 7 del mandato), escrito dentro de la capa

`perfusion_authority/adapter.py::TRANSITIONAL_LAYER` lleva, verbatim y comprobado por prueba:

> «La neutralidad de la compuerta de consciencia es una **solución transitoria de integración, no una afirmación
> fisiológica definitiva**.»
> «El destino es que perfusión y consciencia **emerjan del estado fisiológico común** mediante sus respectivos
> mecanismos.»

con su criterio de retiro verificable: la capa desaparece cuando la consciencia visible deje de leerse del par
`(sbp, spo2, crt)` del motor heredado —comprobable por AST— y el canal neurológico común la gobierne.

---

## 4. El invariante de la frecuencia cardíaca (`TD-673`)

`TD-673`: de los nueve dominios, **dos no tienen ningún invariante** —la frecuencia cardíaca y el ácido-base—, y la
frecuencia es **el dominio que el orden derivado pone a continuación del relleno**; la recomendación era escribirlo
**antes** de conceder ese dominio.

`domain_coherence/` añade **dos** invariantes, con la estructura `Check`/`Finding` de la etapa 3B reutilizada y no
redefinida, y **sin tocar `development_trajectory.py`**, cuyo digesto fija el conjunto de revisión sellado de 3B —la
misma razón que `C-D8` ya dio por escrito—. Los once publicados se corren **tal como están**.

| Invariante | Qué protege | Qué NO exige |
|---|---|---|
| `heart_rate_moves_only_with_its_own_drive` | la frecuencia se mueve cuando y sólo cuando se movió **su** impulso simpático, y en su mismo sentido | no exige taquicardia en un hipotenso; que el impulso se mueva y la frecuencia no es la reserva saturando, y es legítimo |
| `heart_rate_increment_stays_within_the_chronotropic_reserve` | el incremento sobre la frecuencia intrínseca, en **bpm**, nunca supera la reserva, en **bpm** | no lee ningún umbral; si falta una entrada **declara la laguna** en vez de pasar en silencio |

**Dimensionalmente coherente, que es la lección de `C-D8` al revés.** `C-D8` (`TD-371`) es el invariante heredado que
compara `delivery_rel` —referida a la entrega de llegada— con una demanda referida a la normal en reposo, y de ahí
salieron 10 violaciones que la física no cometió. Aquí **cada comparación está declarada** con sus dos lados y su
unidad (`COMPARISONS`), y una prueba comprueba que los dos lados comparten unidad; el control positivo del propio
comprobador mete el defecto de `C-D8` y **se detecta**. Ninguna comparación sin declarar se hace.

**Medido sobre pacientes reales:** los dos casos de GI por los nueve caminos, 18 trayectorias, con la frecuencia
intrínseca y la reserva **leídas del propio núcleo** (`heart_rate_decomposition` y `chronotropic_reserve.reserve_bpm`;
la capa no las calcula y una prueba comprueba que ni siquiera nombra el techo): **0 violaciones y 0 limitaciones**
de la capa nueva. Las **18** violaciones heredadas de ese conjunto (`one_source_for_each_variable`, todas `sbp:`, la
divergencia conocida entre núcleo y sala) son **previas y ajenas**: idénticas en un árbol del commit base.

El ácido-base **sigue sin invariante** y se dice por qué (`COVERAGE`): un invariante sobre una cantidad que ningún
motor calcula daría 0 violaciones por vacuidad y contaría como cobertura.

---

## 5. La lista exacta, medida, de lo que falta para activar la concesión

Leída por `perfusion_authority/requirements.py`, que **mide el árbol** y **no edita la concesión**: su registro sigue con
las ocho condiciones `satisfied: False`, `activation_problems()` sigue nombrando las ocho, `permits()` sigue
devolviendo `False` y la huella `1a8d741b…` no se movió.

### Las cuatro técnicas

| # | Condición | Estado medido | Qué cambió desde que la concesión escribió su frase |
|---|---|---|---|
| T1 | `CERTIFIED_ACTIVE_CORE_LINEAGE` | **ABIERTA** | nada: el núcleo activo es `PHASE2_AMENDMENT_7`, **`CANDIDATE`**, y la compuerta no lo acepta. La cierra una **certificación técnica** sobre un candidato inmutable, no esta etapa |
| T2 | `AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN` | **CERRADA EN EL ÁRBOL** | `TD-652`: la constante es el valor por omisión y la admisibilidad la decide el registro; `authority_domain` ya se cumple para `("crt",)` y la compuerta sigue negándose por otras condiciones |
| T3 | `THE_LEGACY_REASSERTION_OF_THE_FIELD` | **CERRADA EN EL ÁRBOL** | la re-aserción dejó de ser de presión: lee el punto del dominio del sitio y lo construye el adaptador del dominio |
| T4 | `THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED` | **CERRADA EN EL ÁRBOL** | el aislamiento pasó de «construido y medido, no cableado» a correr **dentro** de la transacción, con la restauración **medida** contra el paso heredado y el commit abortando si no cuadra |

**«Cerrada en el árbol» no es «satisfecha».** El registro de la concesión **no se tocó**: marcar una condición como
satisfecha es una decisión, no una medición, y la lectura dice *qué cambió* en vez de reescribir la frase sellada.
Las tres cerradas en el árbol son condición **necesaria y no suficiente**: con las tres cerradas la compuerta sigue
negándose, y eso es lo que las pruebas comprueban.

### Las cuatro docentes — **no son mías**

| # | Aprobación | Quién la cierra |
|---|---|---|
| F1 | `FACULTY_APPROVED_PERFUSION_SNAPSHOT` | una decisión docente sobre la instantánea de perfusión: hoy **no existe** una aprobada |
| F2 | `FACULTY_REVIEWED_TRAJECTORIES_WITH_THIS_OBSERVABLE` | una revisión docente de trayectorias con este observable: **ninguna persona docente las ha revisado** |
| F3 | `FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE` | la decisión sobre la compuerta de consciencia: TR-4 aprobó la neutralidad **como solución transitoria de integración**, y la decisión fisiológica definitiva —que perfusión y consciencia emerjan del estado común por sus mecanismos— sigue pendiente |
| F4 | `FACULTY_DECISION_ON_THE_RENUNCIATION_TO_THE_SUCCESSIONS` | la decisión sobre renunciar a las sucesiones de registros |

---

## 6. Deuda nueva

| Id | Qué |
|---|---|
| `TD-720` | La ranura del adaptador de dominio existe porque un módulo raíz no puede nombrar `perfusion_view.*`. Funciona y está probada, pero significa que **el cableado real de la perfusión sólo se ejercita desde código de prueba**: el día que la concesión se active hará falta una decisión arquitectónica sobre quién llena la ranura en la aplicación. |
| `TD-721` | `laboratory_site` da destino a dos de los tres dominios de laboratorio de `GI-D5`. El tercero —ácido-base— no tiene valor que poner (`TD-671`), y cerrarlo exige fisiología que ninguno de los dos motores tiene hoy. |
| `TD-722` | El invariante de la frecuencia vive en `domain_coherence/`, al lado de los once de `development_trajectory.py`, porque el digesto de ese módulo fija un registro sellado. Son **dos** sitios donde viven invariantes de la misma metodología, y unificarlos exige una sucesión declarada del conjunto 3B. |
| `TD-723` | La restauración de la compuerta falla cerrado para un turno que cruzó más de un minuto. Es correcto hoy —la re-aserción corre sobre turnos que no mueven el reloj—, pero un turno multiminuto con autoridad de perfusión necesitaría el relleno heredado de cada minuto, que nadie guarda. |
