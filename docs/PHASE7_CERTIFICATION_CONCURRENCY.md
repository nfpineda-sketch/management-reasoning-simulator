# Las dos líneas de verificación, medidas

**Decisión que lo autoriza:** punto 1 del mandato del 2026-12-29 — «Revisa la configuración de concurrencia de
GitHub Actions y establece dos líneas independientes … **Comprueba que esta separación funcione realmente** y que
cada informe quede ligado al candidato exacto, entorno, configuración y manifiesto correspondiente.»

## 1. La separación ya existía, y el informe anterior se equivocó

El informe del mismo día dijo que «cada candidato nuevo cancela la certificación del anterior» y nombró tres
certificaciones canceladas. **Era incorrecto.** Medido sobre la API de Actions:

| ejecución | evento | conclusión |
|---|---|---|
| `52456633147` | **push** | cancelada |
| `52456182163` | **push** | cancelada |
| `52451552226` | **push** | cancelada |
| `52455744051` | `workflow_dispatch` | **seguía corriendo** |
| `52451114481` | `workflow_dispatch` | **seguía corriendo** |

Las tres canceladas eran verificaciones de **empuje** de candidatos superados, y cancelarlas es exactamente su
función. **Ningún `workflow_dispatch` fue cancelado nunca** — de los cinco del flujo, cero tienen conclusión
`cancelled`. Los dos recientes seguían corriendo mientras los pushes se cancelaban entre sí.

De modo que no había ningún conflicto que resolver, y **dejar trabajo sin publicar para proteger una certificación
fue una precaución innecesaria**, como el mandato señala.

## 2. Cómo la configuración lo consigue: dos barreras

```yaml
group: verificacion-${{ github.workflow }}-${{ inputs.candidato || github.ref }}
cancel-in-progress: ${{ github.event_name == 'push' }}
```

1. **El grupo lleva el SHA del candidato** cuando lo hay, y la rama cuando no. Dos certificaciones de candidatos
   distintos caen en grupos distintos, y una certificación nunca cae en el grupo de la rama.
2. **La cancelación se limita al empuje.** Aunque dos ejecuciones compartieran grupo, un `workflow_dispatch` no
   cancela a nadie.

**Cada barrera protege sola**, que es lo que hace que la separación aguante. Las dos quedan fijadas por
`test_certification_concurrency.py`: si `cancel-in-progress` se vuelve incondicional, o si el grupo deja de
distinguir candidatos, una prueba lo dice.

## 3. Lo que la separación NO cubre

- no impide que una certificación se cancele **a mano** — correcto: una persona debe poder detenerla;
- dos dispatch del **mismo** SHA comparten grupo y **no se deduplican**: el segundo corre entero y gasta ejecutores;
- no garantiza que una certificación **termine**: un fallo, un tiempo de espera o el techo de 6 h la cortan, y eso
  no es una cancelación por concurrencia;
- no liga por sí sola el informe al candidato: eso lo hace la conciliación del manifiesto.

## 4. La ligadura del informe: un defecto corregido

El consolidado ya ligaba las cuatro cosas — `verificacion.py` las llama «la identidad de la corrida» y exige que
coincidan para reanudar: candidato, manifiesto, entorno y configuración. Pero **el resumen que una persona lee en
GitHub borraba el entorno** con `d.pop("entorno", None)`, así que había que descargar el artefacto para saber en qué
máquina y con qué Python se certificó.

**Único cambio ejecutable de esta etapa:** el resumen ya no borra el entorno, y nombra además el ejecutor, los
fragmentos y la **vista previa** del núcleo, que es configuración capaz de cambiar el resultado porque acepta un
núcleo `CANDIDATE`. Mostrarlo no filtra nada: el entorno lleva **nombres** de variables, nunca valores.

No se tocaron la concurrencia, los trabajos, los fragmentos ni la conciliación, y **los candidatos en certificación
no se modificaron**: son commits inmutables y un commit nuevo no los altera.
