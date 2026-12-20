#!/bin/bash
# Levanta un PostgreSQL desechable en el contenedor y deja la URL que las pruebas de persistencia piden.
#
# Por qué existe: la suite omite las pruebas que exigen `MRS_TEST_POSTGRES_URL` cuando la variable no está puesta, y
# esa omisión es silenciosa. Medido el 2026-12-20: son 24 pruebas de persistencia en cinco archivos, y ninguna
# corrida de nivel 3 las habia ejercitado nunca. PostgreSQL 16 está instalado en la imagen y `psycopg` 3 también, así
# que el hueco era de configuración y no de dependencias.
#
#   source .claude/skills/verificar-y-entregar/scripts/postgres_desechable.sh   # arranca y exporta la URL
#   python3 -m pytest -q $(grep -rl MRS_TEST_POSTGRES_URL --include='test_*.py' .)
#   pg_desechable_detener                                                       # al terminar
#
# El servidor escucha sólo en 127.0.0.1, con una base que se tira al detenerlo. No toca el repositorio, no guarda
# datos reales y no abre ningún puerto hacia fuera. El directorio va FUERA del scratchpad porque PostgreSQL rehúsa
# correr como root y el usuario `postgres` no puede entrar en él.
set -u
PG_BIN=${PG_BIN:-/usr/lib/postgresql/16/bin}
PG_HOME=${PG_HOME:-/var/tmp/mrs-pg}
PG_PORT=${PG_PORT:-55432}

pg_desechable_arrancar() {
  rm -rf "$PG_HOME"; mkdir -p "$PG_HOME/data" "$PG_HOME/sock"; chown -R postgres:postgres "$PG_HOME"
  su postgres -s /bin/bash -c "$PG_BIN/initdb -D $PG_HOME/data -U mrs --auth=trust -E UTF8" > "$PG_HOME/initdb.log" 2>&1 || {
    echo "initdb fallo; mira $PG_HOME/initdb.log" >&2; return 1; }
  su postgres -s /bin/bash -c "$PG_BIN/pg_ctl -D $PG_HOME/data -o '-p $PG_PORT -k $PG_HOME/sock -c listen_addresses=127.0.0.1' -l $PG_HOME/server.log -w start" || return 1
  psql -h 127.0.0.1 -p "$PG_PORT" -U mrs -d postgres -c "create database mrs_test;" > /dev/null || return 1
  export MRS_TEST_POSTGRES_URL="postgresql://mrs@127.0.0.1:$PG_PORT/mrs_test"
  echo "MRS_TEST_POSTGRES_URL=$MRS_TEST_POSTGRES_URL"
}

pg_desechable_detener() {
  su postgres -s /bin/bash -c "$PG_BIN/pg_ctl -D $PG_HOME/data -w stop" > /dev/null 2>&1
  rm -rf "$PG_HOME"; unset MRS_TEST_POSTGRES_URL; echo "postgres desechable detenido y borrado"
}

pg_desechable_arrancar
