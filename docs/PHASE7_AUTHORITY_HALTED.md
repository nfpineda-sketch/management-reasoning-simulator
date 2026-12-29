# La autoridad viva de GI está detenida, y re-ligar la concesión no bastó

*2026-12-29. Punto 2 del mandato nocturno: «Tenemos 25 de 31 casos ejecutables sobre el núcleo, pero solamente dos
con autoridad parcial». **Medido: esos dos no la tienen ahora mismo.***

## 1. Lo que dice la compuerta

Con la configuración de desarrollo y los **nombres reales** de las variables que `runtime_authority` lee
(`MRS_PHASE3_AUTHORITY`, `MRS_PHASE3_AUTHORITY_ENVIRONMENT=development`,
`MRS_PHASE3_AUTHORITY_SNAPSHOT=GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`), para `gi_bleed_57m`:

```
CONCEDIDA: False
condiciones que fallan: ['authority_flag', 'phase2_digest']
  - the authority process flag MRS_PHASE3_AUTHORITY is not set to the authority mode
  - the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage:
    CANDIDATE (active_core_certified)
```

Lo mismo para `gi_bleed_72f`. Son los **dos únicos** casos que la concesión nombra.

## 2. La diferencia entre las dos condiciones que fallan

| condición | qué es | cómo se arregla |
|---|---|---|
| `authority_flag` | configuración del operador (el modo exacto de la bandera) | poniendo el valor correcto |
| **`phase2_digest`** | **el núcleo activo debe ser un miembro CERTIFICADO del linaje** | **sólo certificando** |

Se comprobó por prueba que **ninguna cantidad de configuración mueve la segunda**: añadiendo cuanta variable se
quiera, `phase2_digest` sigue en `False`.

## 3. Re-ligar se hizo bien, y aun así no alcanza

Las re-ligaciones de las Enmiendas 6 y 7 **no fueron un error ni un paso omitido**: la concesión viva
(`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11`) está correctamente atada a `PHASE2_AMENDMENT_7`, con
`kind: LINEAGE_REBIND_ONLY`, `new_authority: False`, el mismo alcance y la misma instantánea. Lo que re-ligar
**no puede** cambiar —ni debe— es si el núcleo está **certificado**.

Dicho de otro modo: **re-ligar mantiene la concesión válida; certificar es lo que la vuelve ejecutable.**

## 4. Consecuencia para el orden del trabajo

**El punto 1 del mandato (certificar) es precondición del punto 2 (transferir autoridad), no una línea paralela.**

Mientras `PHASE2_AMENDMENT_7` siga `CANDIDATE`:

- los dos casos de GI **no se sostienen en el núcleo con autoridad**, ni siquiera parcialmente;
- la brecha real del punto 2 no es «2 de 31 con autoridad parcial», es **0 de 31 ahora mismo**;
- avanzar con más observables, más adaptadores o más familias **no cambia nada de esto**, porque todos esos
  caminos pasan por la misma compuerta.

Esto **no es un defecto**: es la compuerta funcionando como se diseñó —falla cerrado ante un linaje sin
certificar— y es el precio declarado de abrir dos enmiendas seguidas. Pero **sí cambia la prioridad**: la
certificación no es un trámite administrativo, es lo que devuelve la autoridad a los únicos dos casos que la
tenían.

## 5. Lo que esta línea NO hizo

- No encendió nada: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, comprobado por prueba.
- No tocó la concesión, la instantánea, `clinical_core/`, el lector ni ningún registro sellado.
- No certificó nada: la Enmienda 7 sigue `CANDIDATE`.
