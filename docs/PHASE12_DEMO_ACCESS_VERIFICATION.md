# Verificación del acceso a la demostración estable

**Qué es.** Lo que se pudo comprobar del despliegue el 2026-12-30, apartado 18 del mandato integral, y lo que
**no** se pudo comprobar y por qué. El mandato dice «No afirmes que el despliegue se actualizó sin comprobarlo»:
este documento separa una cosa de la otra y no declara verificado nada que no se haya medido.

**Qué no es.** No es un despliegue, no cambia la rama `demo-estable`, no toca su configuración en Streamlit
Cloud y no mezcla ningún mecanismo experimental con esa versión.

*[2026-12-30, apartado 14 del mandato nocturno: **la conclusión de este documento quedó superada por medición**, y lo
que sigue escrito abajo se conserva porque la observación era cierta y reproducible; lo que no era cierto es su causa.
`curl -L` **no guarda cookies**, de modo que repetía sin fin el apretón de manos de sesión que Streamlit Cloud hace
antes de servir la aplicación: con un tarro de cookies, la misma petición al mismo URL termina en **HTTP 200** y **3**
redirecciones, y `/healthz` devuelve `{"status":"ok"}`. La aplicación **está corriendo y se sirve**; la «decisión
pendiente» del final —si la demostración debe poder abrirse sin cuenta— estaba fundada en un hecho que no era tal y
**no hay que tomarla**. Las dos mediciones contrastadas, con sus comandos, están en
`docs/revision/RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md` §4 bis, que es ahora la fuente vigente del estado del despliegue.
Lo que sigue sin poderse medir desde una sesión sin navegador es lo que viaja por el websocket: la huella servida, la
rama que el despliegue apunta y los pasos 2 a 9 de la verificación.]*

## Lo comprobado

| Comprobación | Resultado | Cómo se midió |
|---|---|---|
| La rama `demo-estable` sigue donde estaba | `b3c9c58a` · *Una prueba afirmaba que ningún campo de un paso es una ruta de encuadre (TD-518)* | `git log --oneline -1 origin/demo-estable` |
| Ningún mecanismo experimental se mezcló con ella | la rama no se tocó en esta jornada | la jornada publica en `clinical-encounter-v0.13`; `demo-estable` no aparece en ningún push |
| El dominio responde | **HTTP 303**, 142 bytes, 0,43 s | `curl` a `https://clinical-management-reasoning-dev.streamlit.app/` |
| Qué sirve esa respuesta | una redirección a `share.streamlit.io/-/auth/app?redirect_uri=…` | el cuerpo de la respuesta es el enlace «See Other» a la pantalla de autenticación |
| Qué ocurre siguiendo la redirección | **bucle de autenticación**: `curl -L` agota los 50 saltos y termina en `/-/login?payload=…` | `curl -sSL --max-time 60`, salida `(47) Maximum (50) redirects followed` |

## El hallazgo

**Un visitante nuevo no abre la aplicación: el dominio exige autenticación de Streamlit Cloud.** Sin sesión, la
URL no sirve la aplicación en ningún momento; redirige a la pantalla de acceso y, al seguir las redirecciones,
entra en un bucle de login. Es lo que encontraría cualquier persona a la que se le pase el enlace.

No está determinado aquí **por qué**: la aplicación puede estar configurada como privada, o puede estar detenida
y la plataforma pedir acceso para reanudarla. Las dos se distinguen en la consola de Streamlit Cloud, que
necesita las credenciales de la cuenta y por tanto una acción de la persona dueña del despliegue. **Esto no se
puede resolver desde esta sesión.**

## Lo que no se pudo comprobar, y por qué

El apartado 18 pide verificar también huella del build, inicio de sesión en la app, órdenes, evolución,
reevaluación, cierre, Management Trace y experiencia del visitante nuevo. **Ninguna de esas ocho se verificó**,
por una sola causa aguas arriba: sin pasar la autenticación no hay aplicación que recorrer. No se intentó
sortearla, y no se intentará.

Las otras dos direcciones que el repositorio menciona (`clinical-management-reasoning-ai`, que es el valor por
omisión de `MRS_PUBLIC_APP_URL` según `TD-75`, y `clinical-management-reasoning-pilot`) **no son alcanzables
desde esta sesión**: la política de red la rechaza con 403 antes de salir. No se insistió.

## Decisión pendiente

La tiene la persona dueña del despliegue, y es una sola: **si la demostración debe poder abrirse sin cuenta.**

* Si **sí**, el cambio está en la consola de Streamlit Cloud, en la configuración de acceso de la aplicación, y
  hay que hacerlo desde allí; el mandato advierte expresamente: «No borres ni recrees una aplicación si existe
  riesgo de perder su enlace», así que la vía es cambiar el acceso de la aplicación existente, nunca recrearla.
* Si **no** —si se quiere deliberadamente que sólo entren personas con cuenta autorizada—, entonces el
  despliegue está como debe y lo que hay que corregir es la expectativa de «experiencia del visitante nuevo» del
  apartado 18, que en ese caso no aplica.

Hasta que eso se resuelva, las ocho comprobaciones restantes del apartado 18 quedan **no verificadas**, y así se
informan: no como aprobadas, y no como falladas.
