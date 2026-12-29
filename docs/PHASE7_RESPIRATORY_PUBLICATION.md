# La PaCO2 publicada, y el deterioro que no se veía

**Decisión que lo autoriza:** punto 4 del mandato nocturno del 2026-12-29 (`TD-605`, `TD-606`).

## 1. Publicar la PaCO2 no abrió ninguna enmienda, y así fue a propósito

Medido antes de escribir una línea: **el núcleo ya calculaba la PaCO2 y el pH**.
`clinical_core.derived.respiration(state, anchors, profile)` devuelve una estructura `Respiration` con **diez**
cantidades (`intrinsic_rr`, `acid_burden`, `bicarbonate`, `drive`, `respiratory_rate`, `efficiency`, `ventilation`,
`resting_paco2`, `paco2`, `ph`). Lo único que pasaba es que la vista `Derived` —la que una pantalla leería— **no
las llevaba**.

Así que esto **no es física nueva ni un parámetro nuevo**: es exponer en la capa lo que el núcleo ya calcula. Por
eso `runtime_respiratory_view.py` vive **fuera** de `clinical_core/`, no edita ni una línea suya, **no abre la
Enmienda 8 del linaje** y **no altera el candidato en certificación**.

**La guarda de aislamiento mordió la primera versión**, que importaba `clinical_core.derived`. La respuesta **no
fue añadirla a una lista de excepciones**: se **invirtió la dependencia**. La vista ahora **recibe** la estructura
ya calculada y **no importa el núcleo** (cero imports, comprobado). Quien ya tiene permiso para alcanzarlo —la capa
de sombra o el código de prueba— la construye y se la pasa.

El censo de módulos raíz sube de **369 a 370**, declarado en la propia guarda con su motivo, no escondido.

## 2. El hallazgo clínico: el deterioro del asma es hipercápnico, no hipoxémico

| `asthma_49m` (severa) | min 0 | min 60 |
|---|---:|---:|
| **SpO2** | 89,0 | **89,0** |
| PaCO2 | 95,62 | **105,69** |
| pH | 7,026 | **6,983** |
| eficiencia mecánica | 0,4183 | 0,3785 |

La SpO2 **no se mueve ni una décima en 60 minutos**, mientras la PaCO2 sube 10 mmHg y el pH cae a 6,98 — acidosis
respiratoria grave. En `asthma_24f`: SpO2 clavada en 90,0, PaCO2 48,69 → 59,47, pH 7,253 → 7,192.

**Lo único que la aplicación muestra es precisamente lo único que no cambia.** Ésa es la causa de fondo del **0 de
11** del asma en el puente curricular: su deterioro existe, es grande, y no llegaba a ningún observable publicado.
Y el opioide está igual: PaCO2 de arranque **93,21** y **82,40** mmHg.

## 3. La compensación ventilatoria existe y se consume

`ventilation > efficiency` significa que la taquipnea compensa la mecánica.

| | margen min 0 | margen min 60 |
|---|---:|---:|
| `asthma_24f` | **0,2143** | **0,1232** |
| `asthma_49m` | 0,0000 | 0,0000 |

En el caso leve la ventaja **se consume sola**, y la frecuencia respiratoria **baja** de 21,65 a 19,59 mientras el
pH cae: el patrón del asma que progresa al fracaso ventilatorio, el paciente que se cansa. En el severo **no queda
compensación que dar** desde el minuto 0: la frecuencia está pegada a la intrínseca (16,00).

El agotamiento progresa de forma **monótona** en los dos casos (eficiencia que cae, PaCO2 que sube) y **sin ninguna
constante de tiempo nueva**: es la lectura del curso que el núcleo ya produce.

## 4. Las intervenciones respiratorias

El oxígeno al 40 % **sube la SpO2 en los siete casos** de las cuatro familias respiratorias y **deja la PaCO2
quieta** en seis de siete. El único que la mueve es `pulmonary_embolism_61m` (28,98 → 29,52), donde el oxígeno
alivia el impulso hipoxémico y con ello la ventilación. **Clínicamente correcto: el oxígeno corrige la hipoxemia,
no la hipercapnia.**

**El broncodilatador no está mapeado.** El adaptador del asma mapea `('oxygen',)` y nada más: la familia puede
deteriorarse y **no puede responder a su propio tratamiento**. Mapearlo exigiría un contribuyente que devuelva
eficiencia mecánica, y eso es una magnitud: **decisión docente, no se inventa aquí**.

## 5. Lo que esto NO hace

- no edita `clinical_core/` **ni lo importa**;
- no abre ninguna enmienda ni altera el candidato en certificación;
- no declara ninguna ganancia del distress (`TD-606` sigue abierta);
- no mapea el broncodilatador;
- no cablea la PaCO2 a ninguna pantalla ni concede autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
