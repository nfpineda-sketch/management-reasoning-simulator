# Runbook de despliegue · `demo-estable`

**Para quien administra el despliegue independiente en Streamlit.** Este documento es completo y autosuficiente: no
hace falta leer otro para dejar la demostración funcionando. Todo lo que dice está **verificado sobre el árbol de
`b3c9c58`**, en una copia limpia de esa cabeza, no recordado ni supuesto.

| | |
|---|---|
| rama | `demo-estable` |
| cabeza | `b3c9c58a224be7a0a80e061119909103f21ce20f` |
| huella de build | **`c2a10836f0e8`** |
| rótulo completo | `v0.24.13-clinical-encounter · build c2a10836f0e8` |
| archivo de entrada | `app.py` |
| intérprete | CPython 3.11 |

---

## 0. La huella, conciliada

El mandato pide conciliar «la huella informada y la que figura en el paquete de entrega certificado». Hecho, y el
resultado es que **no hay discrepancia entre esas dos**: `docs/revision/PAQUETE_REGRESO_2026-12-27.md` dice que tras
el reinicio debe servir `c2a10836f0e8`, y al calcularla en una **copia limpia** de `b3c9c58` —`git worktree` nuevo,
sin nada del árbol de trabajo— `build_identity.fingerprint()` devuelve exactamente `c2a10836f0e8`.

Lo que sí convive en los documentos son **tres** huellas, y conviene no confundirlas:

| huella | qué es | sigue válida para |
|---|---|---|
| `7ff2ff44522b` | lo que servía el despliegue **antes** de esta consolidación | nada: es el estado anterior |
| `2cefbc7f68a9` | la cabeza del 2026-12-27, **superada** por `TD-507` a `TD-512` | nada: queda nombrada y no se borra |
| **`c2a10836f0e8`** | **`b3c9c58`, la cabeza de `demo-estable`** | **lo que debe servir** |

Hay además una huella que **no** pertenece a esta rama y que aparece en informes de desarrollo: `65f376afe3f6`, que es
la de `fc4160e`, una cabeza de la rama de desarrollo. Si la ves en la portada, el despliegue está apuntando a
desarrollo y no a `demo-estable`.

**La huella no revela nada.** Son doce caracteres hexadecimales de un digesto: no llevan archivo, ni contenido, ni
rama, ni commit, y no se pueden convertir de vuelta en ninguno de ellos. Por eso la portada puede escribirla **antes**
del acceso, y por eso sirve para comprobar qué versión está servida sin entrar.

---

## 1. Qué hace falta antes de encender nada

### 1.1 Base de datos: PostgreSQL, y no es opcional

La demostración usa **cuentas individuales persistentes**, de modo que necesita una base de datos que sobreviva a los
reinicios. Streamlit Community Cloud tiene un sistema de archivos **efímero**, y el propio código lo sabe:

- `MRS_DATABASE_URL` debe ser un DSN de PostgreSQL: empieza por `postgres://` o `postgresql://`. Cualquier otro
  esquema que no sea `sqlite:///` se **rechaza al abrir el almacén**.
- SQLite (`sqlite:////ruta/absoluta/accounts.sqlite3`) existe **sólo para desarrollo local** y exige además
  `MRS_ALLOW_LOCAL_SQLITE=true`. En la nube **no sirve aunque la pongas**: el código detecta Streamlit Cloud por la
  ruta del checkout (`/mount/src/…`) o por `STREAMLIT_CLOUD` / `STREAMLIT_SHARING`, y cierra el acceso con
  «Account access requires persistent database storage».
- Los controladores ya están en `requirements.txt` y no hay que añadir nada: `psycopg[binary]>=3.2,<4` y
  `psycopg-pool>=3.2,<4`.
- El esquema se crea solo. `AccountStore` inicializa las tablas al abrirse (`mrs_users`, `mrs_sessions`,
  `mrs_invites`, `mrs_login_attempts` y las del simulador), y la configuración de conexión se cachea por proceso para
  no reinicializar en cada *rerun* de Streamlit. **Las identidades y los permisos nunca se cachean**: se leen del
  almacén en cada *rerun*.
- Cualquier PostgreSQL gestionado sirve (Neon, Supabase, RDS, Cloud SQL). Requisito real: accesible por TLS desde
  Streamlit Cloud y con un usuario que pueda crear tablas en su esquema.

> **Un error de base de datos nunca llega al navegador.** Se registra en el log de la aplicación, redactado y con el
> paso que falló nombrado —conexión o *bootstrap*—, y a la persona sólo le llega una frase de acceso cerrado. Si algo
> no funciona, **el log es donde está la causa**; la pantalla no la va a decir.

### 1.2 Autenticación: modo de cuentas

| variable | valor | qué pasa |
|---|---|---|
| `MRS_AUTH_MODE` | `accounts` | **el modo de la demostración**: cuentas individuales, roles e invitaciones |
| `MRS_AUTH_MODE` | `shared` *(por omisión)* | la puerta heredada de contraseña compartida, que lee `APP_PASSWORD` de los *secrets* |
| `MRS_AUTH_MODE` | cualquier otra cosa | **falla cerrado**: «Access is temporarily closed…». No cae a compartido ni a anónimo |

Los roles son exactamente tres: `resident`, `faculty`, `admin`.

### 1.3 Inicialización administrativa

La primera cuenta administradora se crea **por configuración**, no por pantalla. Dos variables, y van **las dos o
ninguna**:

| variable | contenido |
|---|---|
| `MRS_ADMIN_USERNAME` | el nombre de usuario de la administradora |
| `MRS_ADMIN_PASSWORD_HASH` | el **hash**, nunca la contraseña |

Si pones una sola, el acceso **falla cerrado** con «The administrator account configuration is incomplete».

**El hash tiene un formato exacto** y el código lo comprueba: `pbkdf2_sha256$<rondas>$<sal>$<digesto>`, cuatro partes
separadas por `$`, con 600 000 rondas. Un `md5$…` se rechaza diciendo «its algorithm reads 'md5'; it has to be
pbkdf2_sha256».

Para generarlo, en una copia del repositorio y **sin que la contraseña quede en el historial del shell**:

```bash
python3.11 -c 'import getpass, account_store; print(account_store.hash_password(getpass.getpass("Contraseña: ")))'
```

Pega **sólo la salida** en el *secret* `MRS_ADMIN_PASSWORD_HASH`. La contraseña en claro no va a ninguna parte: ni al
repositorio, ni a los *secrets*, ni a este documento.

**El *bootstrap* nunca pisa nada.** Si ya existe una cuenta administradora —aunque esté desactivada— no crea otra y no
reemplaza la existente: devuelve falso y sigue. Así que dejar las dos variables puestas después del primer arranque es
inofensivo, y quitarlas también.

### 1.4 Las cuentas de las dos personas docentes: invitaciones individuales

Una vez dentro como administradora, cada cuenta docente se crea con una **invitación de un solo uso**:

1. En el portal de cuentas, con la sesión administradora abierta, aparecen los controles de administración. Elige
   **«Invite role» → `faculty`** y pulsa **«Create invitation»**. El código se muestra en pantalla, con un botón
   **«Hide invitation»** para ocultarlo cuando ya lo hayas copiado. («Training year» sólo aparece para el rol
   `resident`.) La propia pantalla lo advierte: *«Invitations define access privileges. Send each invitation
   privately to its intended user.»*
2. Entrega el código a esa persona **por un canal que no sea este repositorio**.
3. La persona se registra con su propio nombre de usuario y su propia contraseña (`register(username, password,
   invite_code)`). El código queda **consumido**: una invitación no sirve dos veces, y una caducada o ya usada
   responde «The invitation is invalid, expired, or already used».

Son dos invitaciones, una por persona. **No compartas una sola entre las dos**: el registro quedaría atribuido a una
cuenta y la otra no podría entrar.

> **No se envían las invitaciones desde aquí.** El encargo lo dice expresamente y este runbook no lo cambia: los
> códigos se entregan a mano.

### 1.5 Protección de la cuenta

Está implementada y no hay que configurarla: tras **5 intentos fallidos** el usuario queda bloqueado **15 minutos**,
contados por un cubo asociado al nombre de usuario. La sesión dura **12 horas** por omisión. Una sesión expirada,
revocada, desactivada o cuya identidad no coincide **pierde todo el estado clínico local** antes de que otra cuenta
pueda entrar.

---

## 2. Interruptores docentes

Los tres están **apagados por omisión** y los tres **fallan cerrado** si se nombran mal. Con la bandera ausente —que
es el caso de un despliegue ordinario— la aplicación hace **una consulta del entorno y no importa nada**: el texto
visible no cambia en absoluto.

| variable | qué enciende | para esta demostración |
|---|---|---|
| `MRS_FACULTY_DEVELOPMENT_REVIEW` | el entorno docente de revisión controlada: las páginas de revisión de trayectorias (primera revisión, re-revisión ciega, tono, titulación, traza de manejo y el cuadro completo de la etapa 3B) | **déjala apagada**, salvo que quieras mostrar la revisión docente; exige cuenta `faculty` y configuración completa, y detiene la página si falta cualquiera de las dos |
| `MRS_PHASE3_GI_PILOT` | el piloto controlado de desarrollo de la hemorragia digestiva | **apagada**. El piloto con residentes está pospuesto |
| `MRS_CURRICULUM_CANDIDATE_REVIEW` | la revisión docente de candidatos curriculares, que **reemplaza** el tablero de una cuenta docente | **apagada** salvo que la quieras mostrar; falla cerrado ante contraseña compartida o cuenta de residente |

Otros interruptores que conviene conocer, aunque no haya que tocarlos:

| variable | efecto |
|---|---|
| `MRS_OFFLINE_CASES` | **modo sin proveedor**: cualquier clave de proveedor resuelve a cadena vacía *dondequiera que se lea*. Es la garantía de que no hay llamadas pagadas |
| `MRS_IMAGE_REQUIRE_REVIEW` | exige que una fotografía esté aprobada antes de mostrarse; con el banco de imágenes apagado, la sala muestra la vista neutral |
| `MRS_IMAGE_BANK` | el banco de imágenes. **Apagado**: sin generación y sin llamadas externas |
| `MRS_LANGUAGE` | el idioma de la interfaz |
| `MRS_PAID_GENERATION` / `MRS_FREE_GENERATION` | generación de casos. **No las enciendas**: implican gasto |

---

## 3. Puesta en marcha, en orden

1. **Crea la base PostgreSQL** y anota su DSN.
2. **Genera el hash** de la contraseña de administradora con el comando de §1.3.
3. En Streamlit Cloud, apunta la aplicación a la rama **`demo-estable`** y al archivo **`app.py`**.
4. En **Secrets**, pon exactamente esto, sin comentarios y sin nada más:

   ```toml
   MRS_DATABASE_URL = "postgresql://usuario:contraseña@host:5432/basededatos?sslmode=require"
   MRS_AUTH_MODE = "accounts"
   MRS_ADMIN_USERNAME = "<nombre de la administradora>"
   MRS_ADMIN_PASSWORD_HASH = "pbkdf2_sha256$600000$...$..."
   MRS_OFFLINE_CASES = "true"
   ```

   Los *secrets* de Streamlit y las variables de entorno se leen **por el mismo camino**: primero `st.secrets`, luego
   el entorno. Cualquiera de los dos sitios sirve; los *secrets* son el sitio para lo que no debe verse.
5. **Reinicia la aplicación** para que tome la rama y los *secrets* nuevos.
6. **Comprueba la huella sin entrar** (§4).
7. **Entra como administradora** y crea **dos invitaciones** de rol `faculty` («Invite role» → `faculty` →
   «Create invitation»), una por persona.
8. Entrega los dos códigos a mano.

---

## 4. Verificación, en este orden

Cada paso es observable y ninguno exige confiar en el anterior.

| # | qué se comprueba | cómo | qué debe verse |
|---|---|---|---|
| 1 | **la versión servida** | abre la URL, sin entrar | el rótulo **`v0.24.13-clinical-encounter · build c2a10836f0e8`**. Si dice `7ff2ff44522b`, el reinicio no tomó la rama; si dice `65f376afe3f6`, está apuntando a desarrollo |
| 2 | **la base responde** | la pantalla de acceso se dibuja con sus campos | si en su lugar sale «Account access is temporarily unavailable», el DSN está mal o la base no acepta la conexión: **mira el log**, no la pantalla |
| 3 | **el modo de cuentas** | la puerta pide usuario **y** contraseña | si pide una sola contraseña, `MRS_AUTH_MODE` no quedó en `accounts` |
| 4 | **el ingreso administrativo** | entra con las credenciales de §1.3 | el tablero de administración, con la creación de invitaciones |
| 5 | **una invitación funciona** | regístrate con un código en una ventana privada | la cuenta queda creada y el código **ya no sirve** una segunda vez |
| 6 | **un encuentro completo** | con una cuenta docente, abre un caso, da órdenes, avanza el reloj y ciérralo | el encuentro llega al cierre sin error |
| 7 | **el Management Trace** | en «My encounters», antes de cualquier puntaje | el registro clínico, en español, sin digestos ni códigos de procedencia, y diciendo que es el registro y **no** un análisis de IA |
| 8 | **la lectura curricular** | en la pantalla del intento, con cuenta docente | la evidencia por comportamiento, **nunca** un juicio ni un puntaje |
| 9 | **sin gasto** | revisa el panel del proveedor | **cero llamadas**. Con `MRS_OFFLINE_CASES` la clave resuelve a vacía dondequiera que se lea |

---

## 5. Lo que este runbook **no** cubre, y por qué

- **No tengo acceso administrativo a Streamlit Cloud** desde esta sesión, y `data.streamlit.io` está fuera de la lista
  de hosts permitidos (`connect_rejected, HTTP 403`), así que **no puedo leer la huella desplegada**. El paso 1 de §4
  lo tiene que hacer una persona con el navegador abierto.
- **No puedo publicar etiquetas**: `git push` de una etiqueta responde HTTP 403 en este entorno. Las ramas sí se
  publican. Por eso la versión estable se identifica por **commit y huella**, no por una etiqueta.
- **No se envían invitaciones** desde aquí, por instrucción expresa.
- **No se tocan** la base de datos, las credenciales ni los permisos de ningún despliegue existente, ni se elimina el
  anterior.
- El nivel 2 de `b3c9c58` está **verificado en CI** con los cuatro fragmentos verdes, el manifiesto conciliado y cero
  omisiones por configuración. Eso es **certificación técnica**: no es validación clínica ni educativa.

---

## 6. Si algo falla

| síntoma | causa que el código declara | qué hacer |
|---|---|---|
| «Access is temporarily closed. The account mode is not configured correctly.» | `MRS_AUTH_MODE` no es `shared` ni `accounts` | corrige la escritura |
| «Account access is temporarily unavailable. Ask the administrator to configure persistent account storage.» | `MRS_DATABASE_URL` vacía | ponla |
| «Account access requires persistent database storage. Local test storage is not enabled for this deployment.» | DSN de SQLite en la nube | usa PostgreSQL |
| «…The administrator account configuration is incomplete.» | sólo una de las dos variables de administración | pon las dos o ninguna |
| «The administrator password hash is unusable: …» | el hash no es `pbkdf2_sha256$…` | regenéralo con §1.3 |
| «Account access is temporarily unavailable. Please contact the application administrator.» | fallo al abrir la base o al inicializar | **el log de la aplicación** nombra el paso y la causa, redactados |
| la portada muestra otra huella | la rama o el reinicio | reapunta a `demo-estable` y reinicia |
