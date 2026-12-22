# Fase 5 · El criterio de priorización del enrutado, cruzado y medido (2026-12-22)

**Estado: medición derivada.** Documento **generado** por `test_routing_priority.render_all()`: si cambia, se
regenera con esa función y nunca a mano. No enruta nada, no cambia ninguna pantalla, no toca la persistencia y no
abre ninguna compuerta.

La decisión docente del 2026-12-22 resolvió `FD-ROUTE-10`: el segundo lote y los siguientes se priorizan **cruzando**
coste de integración, relevancia clínica, dependencias arquitectónicas, frecuencia de ejecución real e impacto sobre
la experiencia del encuentro, y «no dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza».
Esto es ese criterio implementado: las cinco columnas se miden, el orden sale de ellas y el lote es el prefijo
elegible de ese orden.

## 1 · Las cinco columnas, y qué mide cada una

| columna | qué se mide exactamente |
|---|---|
| `coste_de_integracion` | el nivel `N0`–`N4` del bloqueo más caro presente, reutilizado de la capa de coste |
| `relevancia_clinica` | cuántos de los tres canales lee, y si DECIDE sobre la presión y/o la PRESENTA, por AST |
| `dependencias_arquitectonicas` | dependientes transitivos, capa declarada de la Fase 3, sello, y si recibe el estado o sólo un observable |
| `frecuencia_de_ejecucion` | las llamadas al sitio en dos encuentros completos, medidas con un perfilador |
| `impacto_en_la_experiencia` | ejecutado × se vuelve texto × alcanzado por una pantalla |

**La frecuencia no se vuelve a medir aquí: se lee.** El registro `docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY.json` dice que se midió sobre `86ba95f`, el 2026-12-22, con la vista en `off`, así: sys.setprofile + threading.setprofile sobre dos encuentros completos de AppTest en entornos sintéticos aislados, sin red ni credenciales (skill ux-antes-despues), contando CADA LLAMADA a cada función de un módulo de la raíz del árbol. AppTest corre el guion en otro hilo: sin threading.setprofile no se cuenta nada.

**Su límite, dicho donde se usa:** una llamada a la función es una COTA SUPERIOR de las lecturas del dominio que de verdad se ejecutaron: una rama puede saltarse la lectura. No es una cota inferior de nada: cero llamadas significa que el encuentro no ejecutó la función.

| encuentro | perfil | desafío | pasos | funciones distintas ejecutadas |
|---|---|---|---|---|
| `acs_61m_posterior` | `perfil_encuentro_clinico.json` | `R2-02` | 16 | 1344 |
| `gi_bleed_57m` | `perfil_hemorragia_digestiva.json` | `R2-05` | 13 | 1283 |

## 2 · La regla del orden, escrita y no elegida caso a caso

1. primero se parte por la **frecuencia**: lo que ningún encuentro ejecuta va al final, por mandato expreso;
2. dentro de lo ejecutado, primero el **coste** más barato;
3. a igual coste, primero el de más **impacto en la experiencia**;
4. a igual impacto, primero el de menos **dependencias arquitectónicas**;
5. a igual dependencia, primero el de más **relevancia clínica**;
6. y el nombre, para que el orden sea total y reproducible.

**No dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza: un sitio con frecuencia 0 va al FINAL del orden, cualquiera que sea su coste.**

De los **118** sitios del censo, un encuentro completo ejecuta **19**. Los otros 99 no se priorizan, y no porque sean caros: porque ningún encuentro medido los usa.


## 3 · La tabla cruzada de los sitios que un encuentro ejecuta

| # | sitio | coste | llamadas (GI + ACS) | relevancia clínica | dependencias | impacto |
|---|---|---|---|---|---|---|
| 1 | `encounter_generator.py::generate_encounter` | `N1_PANTALLA` | **2** (1 + 1) | `SOLO_COPIA_EL_VALOR`, 2 canales | `no_recibe_el_estado`; 27 dependientes | no |
| 2 | `app.py::format_clinical_update` | `N2_BYTES_FIJADOS` | **7** (2 + 5) | `SOLO_PRESENTA`, 2 canales | `no_recibe_el_estado`; 4 dependientes | sí |
| 3 | `app.py::_vitals_cells` | `N2_BYTES_FIJADOS` | **107** (37 + 70) | `PRESENTA_Y_DECIDE`, 3 canales | `no_recibe_el_estado`; 10 dependientes | sí |
| 4 | `app.py::_trace_observable_delta` | `N2_BYTES_FIJADOS` | **24** (6 + 18) | `PRESENTA_Y_DECIDE`, 2 canales | `no_recibe_el_estado`; 21 dependientes | sí |
| 5 | `app.py::_trajectory_expert_model` | `N2_BYTES_FIJADOS` | **10** (4 + 6) | `SOLO_COPIA_EL_VALOR`, 2 canales | `no_recibe_el_estado`; 7 dependientes | no |
| 6 | `app.py::_trace_state_text` | `N2_BYTES_FIJADOS` | **24** (6 + 18) | `SOLO_COPIA_EL_VALOR`, 2 canales | `no_recibe_el_estado`; 16 dependientes | no |
| 7 | `app.py::management_state_snapshot` | `N3_PERSISTENCIA` | **37** (16 + 21) | `SOLO_COPIA_EL_VALOR`, 2 canales | —; 7 dependientes | no |
| 8 | `observation_consistency.py::check` | `N3_PERSISTENCIA` | **9** (2 + 7) | `SOLO_COPIA_EL_VALOR`, 2 canales | —; 7 dependientes | no |
| 9 | `app.py::learner_vitals_snapshot` | `N3_PERSISTENCIA` | **7** (2 + 5) | `SOLO_COPIA_EL_VALOR`, 2 canales | —; 12 dependientes | no |
| 10 | `family_engine.py::clinical_update` | `N4_SELLADO` | **7** (2 + 5) | `SOLO_PRESENTA`, 2 canales | `bytes_sellados`; 5 dependientes | sí |
| 11 | `event_provenance.py::Watch.__init__` | `N4_SELLADO` | **8** (2 + 6) | `SOLO_COPIA_EL_VALOR`, 1 canales | `bytes_sellados`; 0 dependientes | no |
| 12 | `event_provenance.py::Watch.step` | `N4_SELLADO` | **48** (15 + 33) | `SOLO_COPIA_EL_VALOR`, 1 canales | `bytes_sellados`; 0 dependientes | no |
| 13 | `family_engine.py::_minute` | `N4_SELLADO` | **56** (19 + 37) | `SOLO_DECIDE`, 1 canales | `bytes_sellados`; 20 dependientes | no |
| 14 | `family_engine.py::_surface` | `N4_SELLADO` | **56** (19 + 37) | `SOLO_DECIDE`, 3 canales | `bytes_sellados`; 20 dependientes | no |
| 15 | `family_engine.py::_perfusion_is_recovered` | `N4_SELLADO` | **56** (19 + 37) | `SOLO_DECIDE`, 1 canales | `bytes_sellados`; 21 dependientes | no |
| 16 | `family_engine.py::_endoscopy_minute` | `N4_SELLADO` | **19** (19 + 0) | `SOLO_COPIA_EL_VALOR`, 1 canales | `bytes_sellados`; 22 dependientes | no |
| 17 | `cognitive_generator.py::generate_cognitive_encounter` | `N4_SELLADO` | **2** (1 + 1) | `SOLO_COPIA_EL_VALOR`, 2 canales | `bytes_sellados`, `no_recibe_el_estado`; 28 dependientes | no |
| 18 | `family_engine.py::_arrival_anchors` | `N4_SELLADO` | **2** (1 + 1) | `SOLO_DECIDE`, 1 canales | `bytes_sellados`, `no_recibe_el_estado`; 48 dependientes | no |
| 19 | `clinical_cases.py::_from_catalog` | `N4_SELLADO` | **6** (3 + 3) | `SOLO_COPIA_EL_VALOR`, 2 canales | `bytes_sellados`, `no_recibe_el_estado`; 168 dependientes | no |

## 4 · `N2_BYTES_FIJADOS` es también una cota superior, y medido literal por literal casi no muerde

La capa de coste pone **21** sitios del censo en el nivel de los bytes fijados porque una prueba que abre su módulo fija un literal dentro de esa función. Enrutar mueve el texto de las LECTURAS del dominio y nada más, así que la pregunta se puede medir literal por literal en vez de suponerse:

- sitios del censo con algún literal fijado: **21**;
- sitios cuyo literal fijado **lee un canal** del dominio, de modo que enrutar lo movería: **1**;
- sitios cuyo literal fijado **comparte línea** con una lectura, de modo que hay que comprobarlo después de enrutar: **2**;
- y de los que enrutar movería, los que un encuentro completo **ejecuta**: **0**.

| sitio que enrutar movería | literal que ES una lectura | llamadas |
|---|---|---|
| `clinical_physiology.py::recompute_coupled_physiology` | `current_map < 32 or o["sbp"] < 55` | 0 |

Es el mecanismo que la capa de coste ya había nombrado del otro lado: una prueba de regresión que **fija el texto** de quien lee el dominio. Queda **fuera** del lote por esa misma razón, y mover ese literal es una decisión que no se toma enrutando.

| sitio | literal que comparte línea con una lectura |
|---|---|
| `app.py::format_clinical_update` | `HR is {o["hr"]}/min,` |
| `tools_review_sheets.py::_state` | `presentation` |

**Un literal que no contiene ninguno de los tres canales no cambia porque la lectura de al lado pase por la vista: el texto fijado sigue byte por byte donde estaba. Que comparta LÍNEA con una lectura es señal de que hay que comprobarlo después de enrutar, no de que se rompa; y eso se comprueba volviendo a medir, no prometiéndolo**


## 5 · El lote que el cruce elige

El prefijo elegible del orden: ejecutado por un encuentro, de un nivel que este ciclo puede tocar y aún sin enrutar.

1. `encounter_generator.py::generate_encounter`
2. `app.py::format_clinical_update`
3. `app.py::_vitals_cells`
4. `app.py::_trace_observable_delta`
5. `app.py::_trajectory_expert_model`
6. `app.py::_trace_state_text`

Y lo que queda **fuera por nivel**, que no es un juicio sobre su valor clínico:

| nivel | por qué queda fuera de este lote |
|---|---|
| `N3_PERSISTENCIA` | el valor llega a lo que se almacena: cambiarlo cambia la evidencia de la que cuelgan la traza determinista y los registros ya escritos, y este ciclo no toca la persistencia |
| `N4_SELLADO` | sus bytes entran en un digesto que una prueba viva exige reproducir: enrutarlo exige una sucesión declarada y una decisión docente, como la del lector de órdenes |

Son **13** de los 19 sitios ejecutados, y entre ellos están los dos lectores de la persistencia y los siete del motor de familias, que es donde la medición de coste ya los había puesto.


## Apéndice · cómo se reproduce

Arnés `test_routing_priority.py`; pruebas `test_phase5_routing_priority.py`. Esquema `routing_priority_v1`. Llamadas de IA: **0**.
Huella de la tabla: `c0f58fd8732120b426ca75fee9b143f4ccf18d12f4a3fb314fb7bc4655d17017`.

La huella cubre lo que esta tabla enseña —las cinco columnas de cada sitio y el lote elegido—, **no** la versión del código: cambia cuando cambia una medición.
