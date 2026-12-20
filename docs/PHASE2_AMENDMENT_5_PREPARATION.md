# Preparación de la Enmienda 5 del núcleo común

**Estado: preparación. La Enmienda 5 NO está abierta.** Este documento ordena lo que ya está medido en la rama
`phase-2-amendment-5-common-mechanisms` y dice en qué orden podría integrarse, qué costaría cada pieza y qué queda
fuera. No elige ningún parámetro, no toca `clinical_core/` y no concede ninguna autoridad. Abrir la etapa exige que la
**Enmienda 4 esté certificada**: mientras sea `CANDIDATE`, una etapa encima rompería la reconstrucción del linaje,
porque cada etapa reconstruye a su predecesora y una predecesora no certificada no es un punto de partida válido.

## 1. Lo que hay medido, y lo que cada pieza exige

| Pieza | Qué es hoy | Qué exigiría integrarla | Riesgo sobre lo certificado |
|---|---|---|---|
| **W1 · consciencia bidireccional** | un solo mecanismo para todas las familias, medido fuera del núcleo | un estado común que suba y baje con la causa, con su reversión declarada | toca el canal neurológico compartido, que hoy vale cero en las veinte trayectorias de 3B |
| **W2 · oxígeno suplementario** | la atribución respiratoria verificada (D9): el efecto en el opioide **no** es un artefacto, porque el impulso hipóxico está **estructuralmente no disponible** y el efecto que queda es el de la saturación | nada nuevo en el núcleo: lo verificado es que el mecanismo existente basta | ninguno: es una verificación, no una física nueva |
| **W4 · fracción nutritiva** | `REGIONAL_PERFUSION_CANDIDATE_V1`, con la medición de que **no** cierra la inversión de D5 | la fracción en el núcleo, la integración leyendo entrega **regional** y no global, dos parámetros `PROVISIONAL`, y el relleno capilar leyendo esa perfusión | el relleno capilar es un valor **ADOPTADO** del motor heredado: cambiar lo que lee lo toca |
| **W6 · familia de hipoglucemia** | `HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`, con el hueco **medido**: falta sólo el lector cerebral de glucosa | **una** capacidad: un mapeo glucosa → carga sistémica reversible, `UNSET` por omisión, con la misma forma que el mapeo hipoxémico ya tiene | el menor de los cuatro: una entrada apagada por omisión |

## 2. El orden que el riesgo sugiere, no una decisión tomada

1. **W6 primero.** Es la pieza más pequeña (una entrada, apagada por omisión), ejercita el núcleo con una familia
   nueva sin tocar ningún valor adoptado, y es la que mejor comprueba la tesis de que una familia nueva se paga con
   fisiología general y no con mecanismos propios.
2. **W1 después.** Un estado común bidireccional es la pieza que más familias comparten y la que el hallazgo de 3B
   —el canal neurológico compartido en cero— señala como la siguiente carencia real.
3. **W4 al final, o no en esta etapa.** Exige dos parámetros nuevos y tocar lo que lee el relleno capilar, que es el
   acierto del núcleo y un valor adoptado. Una familia distributiva (anafilaxia) ejercitaría su segunda entrada; sin
   ella, la carga de cortocircuito queda medida y no ejercitada.
4. **W2 no entra como física.** Su resultado es una verificación: el mecanismo que ya existe basta y la atribución es
   correcta. Entra en el registro, no en el núcleo.

## 3. Lo que esta preparación NO decide

Ningún parámetro, ningún umbral, ninguna ganancia, ningún testigo elegido. Ninguna autoridad nueva: la Enmienda 5,
como las cuatro anteriores, nacería **apagada por omisión** y en sombra. Ninguna validación clínica. Ningún
despliegue a residentes. El piloto sigue pospuesto. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 4. Deuda que arrastra

El repunte de etapa es manual y crece con cada enmienda (`TD-185`): abrir la Enmienda 5 obligará a repuntar de nuevo
todos los guardias que hoy nombran a la Enmienda 4. Es trabajo mecánico, no clínico, y conviene cerrarlo antes de
abrir la etapa, no después.
