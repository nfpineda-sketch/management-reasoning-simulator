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

2026-12-21 (adaptación declarada, TD-192): eso lo decía el contrato y el código no lo cumplía. El manifiesto
que el ejecutor escribe es una lista de IDENTIFICADORES de prueba, y tres de ellos —de pruebas que verifican
precisamente el manejo de credenciales— tienen forma de secreto (`…token=private…`, `password@example.org`,
`secret@faculty.example`). El revisor los marcaba y hacía fallar el paso, y con él el trabajo entero: una
certificación en verde quedaba informada como incompleta. Ahora:
  · los dominios que la RFC 2606 reserva para ejemplos (`example.com/net/org` y los dominios de primer nivel
    `.example`, `.test`, `.invalid`, `.localhost`) **no** son datos personales: no hay persona detrás;
  · una coincidencia DENTRO de un identificador de prueba (`archivo.py::test_…`) no es una filtración: viene
    del nombre que el repositorio le puso a una prueba, que es código revisado, no un valor de ejecución.
La exención es ACOTADA y sólo alcanza a los dos patrones heurísticos —la asignación genérica de secreto y el
correo—. Las formas inequívocas de credencial real (PEM, GitHub, AWS, OpenAI) y la variable del proyecto con
valor siguen siendo un hallazgo **esté donde esté**, también dentro de un identificador de prueba.

Uso: revisar_salida.py DIR [DIR...]   ·   código 0 si está limpio, 1 si hay algo que mirar.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

#: Correos que el repositorio ya publica a propósito y no son un hallazgo.
CORREOS_PERMITIDOS = {"noreply@anthropic.com", "t@t"}
#: Dominios que la RFC 2606 reserva para ejemplos y pruebas: no hay persona detrás de una dirección así.
DOMINIOS_DE_EJEMPLO = ("example.com", "example.net", "example.org")
TLD_DE_EJEMPLO = (".example", ".test", ".invalid", ".localhost")
#: Los dos patrones heurísticos, que son los únicos que un identificador de prueba puede eximir.
HEURISTICOS = ("asignación de secreto con valor",)


def _de_ejemplo(correo: str) -> bool:
    """Una dirección en un dominio reservado para ejemplos. No es un dato personal."""
    dominio = correo.rsplit("@", 1)[-1].lower()
    return dominio in DOMINIOS_DE_EJEMPLO or dominio.endswith(TLD_DE_EJEMPLO)


def _dentro_de_un_identificador_de_prueba(texto: str, inicio: int, fin: int) -> bool:
    """Si lo encontrado cae dentro de un identificador de prueba de pytest (`archivo.py::test_…`).

    Se mira la PALABRA que lo contiene, delimitada por espacios y comillas: un identificador es una sola
    palabra con `::` y un segmento que empieza por `test_`. Así un secreto suelto en la misma línea que un
    identificador sigue siendo un hallazgo: la exención es de la palabra, no de la línea.
    """
    # Los corchetes del parámetro son PARTE del identificador (`archivo.py::test_x[caso]`), no un separador: medido el
    # 2026-12-21, incluirlos partía `[token=private]` en una palabra sin `::` y la exención no alcanzaba al caso que la
    # motivó. Se delimita sólo por espacio, comilla, coma y llave.
    separadores = ' \t\n"\',{}'
    izquierda = max((texto.rfind(c, 0, inicio) for c in separadores), default=-1)
    derecha = min((d for d in (texto.find(c, fin) for c in separadores) if d != -1), default=len(texto))
    palabra = texto[izquierda + 1:derecha]
    if "::" in palabra and any(parte.startswith("test_") for parte in palabra.replace("::", "/").split("/")):
        return True
    # 2026-12-22 (adaptación declarada, TD-192 continúa): la exención del 2026-12-21 se escribió sobre el
    # MANIFIESTO, donde una prueba se nombra `archivo.py::test_x[caso]`. En un JUnit XML la misma prueba se
    # nombra en DOS atributos y ninguno lleva `::`: `classname="test_faculty_portal"` y
    # `name="test_public_pdf_url_rejects_credentials_and_private_query_parameters[https://example.org/?token=private]"`.
    # Medido: el fragmento 8 de la certificación 51084603984 pasó con 2367 pruebas, 0 fallas y 0 errores, y el
    # trabajo quedó en rojo por este paso, que informó como hallazgo el nombre de una prueba que verifica
    # precisamente que ese URL se RECHACE. La exención se extiende a ese sitio y a ninguno más: el atributo tiene
    # que llamarse `name` o `classname` y su valor tiene que empezar por `test_`, de modo que un secreto suelto en
    # el mismo XML -o en cualquier otro atributo- sigue siendo un hallazgo.
    return palabra.startswith("test_") and _es_el_valor_de_un_atributo_de_caso(texto, izquierda)


def _es_el_valor_de_un_atributo_de_caso(texto: str, izquierda: int) -> bool:
    """Si el delimitador de la izquierda abre el valor de `name=` o `classname=` de un caso de JUnit."""
    if izquierda < 0 or texto[izquierda] not in "\"'":
        return False
    antes = texto[:izquierda].rstrip()
    return antes.endswith("name=") and not antes.endswith("filename=")

PATRONES = (
    ("clave privada PEM", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("token de GitHub", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("clave de AWS", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("clave de OpenAI", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("asignación de secreto con valor", re.compile(
        r"(?i)\b(password|passwd|secret|token|api[_-]?key|credential)s?\b[\"']?\s*[:=]\s*[\"']?[^\s\"',}\])]{6,}")),
    # TD-464: antes este patrón era `MRS_[A-Z0-9_]+` con cualquier valor, y marcaba la CONFIGURACIÓN del proyecto:
    # una traza de pytest que imprime el entorno sintético de una prueba (`MRS_PHASE3_AUTHORITY': 'limited_common_…`,
    # `MRS_PHASE3_AUTHORITY_STORE': '/tmp/…`) dejaba el paso rojo sin que hubiera un solo secreto. Ahora se restringe
    # a las variables del proyecto que PUEDEN llevar uno, por lo que su nombre significa -- contraseña, clave,
    # testigo, secreto, credencial, o una URL/DSN que admite `usuario:contraseña@`. Las de configuración, que el
    # propio proyecto declara como no secretas, dejan de marcarse. Lo que esto NO cubre y queda declarado: una
    # variable nueva que lleve un secreto y no se llame como ninguna de esas cosas. Las contraseñas y claves
    # genéricas siguen cubiertas aparte por «asignación de secreto con valor», que mira la palabra, no el prefijo.
    ("variable del proyecto que puede llevar un secreto, con valor", re.compile(
        r"\bMRS_[A-Z0-9_]*(PASSWORD|PASSWD|SECRET|TOKEN|KEY|CREDENTIAL|URL|DSN)[A-Z0-9_]*"
        r"[\"']?\s*[:=]\s*[\"']?[^\s\"',}\])]{3,}")),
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
                if nombre in HEURISTICOS and _dentro_de_un_identificador_de_prueba(
                        texto, encontrado.start(), encontrado.end()):
                    continue   # el nombre de una prueba, no un valor de ejecución
                linea = texto.count("\n", 0, encontrado.start()) + 1
                hallazgos.append((f"{ruta}:{linea}", nombre, encontrado.group(0)[:40] + "…"))
        for encontrado in CORREO.finditer(texto):
            correo = encontrado.group(0)
            if correo.lower() in CORREOS_PERMITIDOS or _de_ejemplo(correo):
                continue
            if _dentro_de_un_identificador_de_prueba(texto, encontrado.start(), encontrado.end()):
                continue
            linea = texto.count("\n", 0, encontrado.start()) + 1
            hallazgos.append((f"{ruta}:{linea}", "dirección de correo", correo))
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
