#!/usr/bin/env python3
"""Qué falló en una corrida del ejecutor, legible desde el registro del flujo y sin bajar el artefacto.

POR QUÉ ES UN SCRIPT Y NO UN PASO DEL FLUJO. La lógica vivía escrita a mano dentro del paso del nivel 3, y cuando el
nivel 2 pasó a repartirse en fragmentos (`TD-469`) resultó que **no la tenía**: un fragmento rojo del nivel 2 decía
cuántas pruebas fallaron y no cuáles, y averiguarlo exigía el artefacto, que GitHub sirve desde un host que la red de
la sesión no permite. Copiar el paso habría dejado dos copias de lo mismo. Esto es una, probada, que los dos llaman.

QUÉ IMPRIME, en este orden: las cifras del informe; los archivos con fallas o errores; la clasificación por código de
salida --que separa una regresión real de una prueba incompleta por tiempo de espera y de un defecto del ejecutor,
tres cosas que `archivos_sin_terminar` mezcla--; cada caso rojo de los XML **con el cuerpo de su fallo**, no sólo la
primera línea, porque cuando una prueba compara dos estructuras lo que nombra la causa es el diff; los obreros
caídos; y las omisiones por configuración.

Devuelve 0 siempre: es un informe, no una compuerta. Lo que decide si la corrida sirve es el informe del ejecutor.
"""
from __future__ import annotations

import json
import pathlib
import sys
import xml.etree.ElementTree as ET

#: Cuántas líneas del cuerpo de un fallo se imprimen, y cuánto de cada línea. Medido el 2026-12-22: con 200
#: caracteres de la primera línea no se podía saber qué campo difería.
LINEAS_DEL_CUERPO = 60
ANCHO_DE_LINEA = 300


def desglose(salida: pathlib.Path) -> int:
    """Lo que falló en esa carpeta de salida. `salida` es el directorio que el ejecutor escribió."""
    ruta = salida / "informe.json"
    if not ruta.exists():
        print(f"sin informe en {salida}: la corrida no alcanzó a escribirlo")
        return 0
    informe = json.loads(ruta.read_text(encoding="utf-8"))
    cifras = informe.get("cifras", {})
    print(f"pruebas {cifras.get('pruebas')} | fallas {cifras.get('fallas')} | errores {cifras.get('errores')} | "
          f"omitidas {cifras.get('omitidas')} (por configuracion {cifras.get('omitidas_por_configuracion')})")

    malos = [fila for fila in informe.get("por_archivo", []) if fila.get("fallas") or fila.get("errores")]
    for fila in malos:
        print(f"  ROJO  {fila['archivo']}: fallas {fila.get('fallas')} errores {fila.get('errores')}")

    for clase, cuales in sorted((informe.get("clasificacion_de_salida") or {}).items()):
        if clase not in ("significa", "verde"):
            print(f"  {clase.upper()}: {cuales}")

    cuantas = 0
    for archivo in sorted((salida / "xml").glob("*.xml")):
        try:
            arbol = ET.parse(archivo)
        except Exception:
            continue
        for caso in arbol.iter("testcase"):
            for clase in ("failure", "error"):
                for fallo in caso.findall(clase):
                    cuantas += 1
                    print(f"  [{clase}] {archivo.stem}::{caso.get('name')}")
                    cuerpo = (fallo.text or fallo.get("message") or "").strip()
                    for linea in cuerpo.splitlines()[:LINEAS_DEL_CUERPO]:
                        print(f"        {linea[:ANCHO_DE_LINEA]}")
    if not cuantas:
        print("  ninguna prueba roja en los XML")

    caidas = (informe.get("obreros_caidos") or {}).get("casos") or []
    for caso in caidas:
        print(f"  OBRERO CAIDO  {caso}")
    motivos = (informe.get("omisiones_por_configuracion") or {}).get("motivos") or []
    for motivo in motivos:
        print(f"  OMITIDA POR CONFIGURACION  {motivo}")
    if not malos and not caidas and not motivos:
        print("ningun archivo rojo en esta corrida")
    return 0


def main(argv: list) -> int:
    if len(argv) != 1:
        print("uso: desglose.py <directorio de salida del ejecutor>")
        return 1
    return desglose(pathlib.Path(argv[0]))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
