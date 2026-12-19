#!/usr/bin/env python3
"""Revisa que una salida de verificación no exponga credenciales ni datos personales.

Se corre sobre el directorio de resultados **antes** de publicarlo como artefacto. Mira el texto que el
ejecutor deja: cabecera, informes, logs y JUnit XML. No mira el repositorio.

Qué busca, y por qué cada cosa:
  · claves y tokens con forma reconocible (GitHub, AWS, OpenAI, claves privadas PEM): si aparecen, aparecen;
  · una asignación de secreto con valor (`password=…`, `token: …`, `api_key=…`), que es como se filtran;
  · direcciones de correo, que son datos personales aunque no sean secretos;
  · los nombres de variables de entorno del proyecto **seguidos de un valor**, que es justo el error que este
    ejecutor ya cometió una vez y que su cabecera no vuelve a cometer.

Lo que NO es un hallazgo: el nombre de una variable solo (la cabecera guarda nombres a propósito), la palabra
«password» dentro del nombre de una prueba, y un correo de ejemplo que el propio repositorio ya publica.

Uso: revisar_salida.py DIR [DIR...]   ·   código 0 si está limpio, 1 si hay algo que mirar.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

#: Correos que el repositorio ya publica a propósito y no son un hallazgo.
CORREOS_PERMITIDOS = {"noreply@anthropic.com", "t@t"}

PATRONES = (
    ("clave privada PEM", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("token de GitHub", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("clave de AWS", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("clave de OpenAI", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("asignación de secreto con valor", re.compile(
        r"(?i)\b(password|passwd|secret|token|api[_-]?key|credential)s?\b[\"']?\s*[:=]\s*[\"']?[^\s\"',}\])]{6,}")),
    ("variable del proyecto con valor", re.compile(r"\bMRS_[A-Z0-9_]+[\"']?\s*[:=]\s*[\"']?[^\s\"',}\])]{3,}")),
)
CORREO = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
#: Sólo se mira texto: un XML o un log, no un binario.
SUFIJOS = {".json", ".jsonl", ".log", ".xml", ".txt", ".md", ".yml", ".yaml", ".csv"}


def revisar(raiz: Path) -> list:
    hallazgos = []
    for ruta in sorted(raiz.rglob("*")):
        if not ruta.is_file() or ruta.suffix.lower() not in SUFIJOS:
            continue
        try:
            texto = ruta.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            hallazgos.append((str(ruta), "no se pudo leer", str(error)))
            continue
        for nombre, patron in PATRONES:
            for encontrado in patron.finditer(texto):
                linea = texto.count("\n", 0, encontrado.start()) + 1
                hallazgos.append((f"{ruta}:{linea}", nombre, encontrado.group(0)[:40] + "…"))
        for encontrado in CORREO.finditer(texto):
            if encontrado.group(0).lower() not in CORREOS_PERMITIDOS:
                linea = texto.count("\n", 0, encontrado.start()) + 1
                hallazgos.append((f"{ruta}:{linea}", "dirección de correo", encontrado.group(0)))
    return hallazgos


def main(argv=None) -> int:
    rutas = [Path(a) for a in (argv if argv is not None else sys.argv[1:])]
    if not rutas:
        print(__doc__)
        return 2
    hallazgos = []
    for ruta in rutas:
        if ruta.exists():
            hallazgos += revisar(ruta)
        else:
            print(f"no existe, no se revisa: {ruta}")
    if not hallazgos:
        print(f"limpio: {len(rutas)} directorio(s) revisado(s), sin credenciales ni datos personales")
        return 0
    print(f"{len(hallazgos)} hallazgo(s) que mirar antes de publicar:")
    for donde, que, muestra in hallazgos[:40]:
        print(f"  {que}: {donde}\n    {muestra}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
