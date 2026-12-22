"""El MECANISMO de comparación multiplataforma: dos corridas del mismo candidato, hoja por hoja.

POR QUÉ EXISTE Y QUÉ LO SEPARA DE LO ANTERIOR. `test_numeric_equivalence_analysis.py` dice **de qué está hecho** un
registro: clasifica cada hoja y fija que cinco clases más la ausencia exigen igualdad exacta. Lo que no hace —ni
debe— es comparar dos plataformas: no había con qué. Esto es ese «mecanismo separado de equivalencia numérica
multiplataforma» que el mandato del 2026-12-22 pide mantener **aparte** de la certificación exacta.

LA LÍNEA QUE NO SE CRUZA. El mandato prohíbe dos cosas por su nombre: modificar registros sellados e introducir
tolerancias globales. Este módulo no escribe nada y **no declara ningún límite**. Para una hoja de clase exacta,
cualquier diferencia es una **violación**, sea del tamaño que sea. Para una magnitud continua, la diferencia se
**mide** —en ULP y en términos relativos, agrupada por tipo de magnitud— y se deja sin veredicto: qué límite tendría
cada tipo lo decide una persona docente, y mientras no lo decida, una magnitud que difiere **no está aprobada ni
reprobada**. Un tercer estado, que es el honesto.

Y la razón por la que el reparto importa: un límite único para todas las magnitudes **sería** una tolerancia global,
que está expresamente prohibida. Por eso la medición sale agrupada por nombre de hoja y nunca agregada.

CÓMO SE USA. `instantanea(objeto)` deja la huella de un registro tal como lo ve **esta** máquina, con su plataforma
al lado. Dos máquinas producen dos instantáneas, y `comparar(a, b)` las enfrenta. El veredicto es ternario:
`IDENTICOS`, `VIOLACION_DE_EXACTITUD` (y entonces nombra las hojas) o `SOLO_MAGNITUDES_DIFIEREN`, que **no es un
aprobado**.
"""
from __future__ import annotations

import importlib.util
import json
import math
import platform
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def _taxonomia():
    ruta = RAIZ / "test_numeric_equivalence_analysis.py"
    spec = importlib.util.spec_from_file_location("taxonomia_para_comparar", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


T = _taxonomia()

#: Los tres veredictos. `SOLO_MAGNITUDES_DIFIEREN` no es un aprobado: es «no hay violación de exactitud y nadie ha
#: decidido todavía si estas magnitudes pueden diferir».
VEREDICTOS: tuple = ("IDENTICOS", "VIOLACION_DE_EXACTITUD", "SOLO_MAGNITUDES_DIFIEREN")
NO_ES_APROBADO: str = (
    "SOLO_MAGNITUDES_DIFIEREN no aprueba nada: dice que ninguna hoja de clase exacta difiere y que las magnitudes "
    "que sí difieren quedan medidas y SIN límite. Aprobar exigiría un límite por tipo de magnitud, que es una "
    "decisión docente y que este módulo no toma ni propone."
)


def plataforma() -> dict:
    """Lo que de esta máquina puede cambiar un dígito: la libc, el intérprete y la arquitectura."""
    libc, version_libc = platform.libc_ver()
    return {"python": platform.python_version(), "implementacion": platform.python_implementation(),
            "maquina": platform.machine(), "sistema": platform.system(),
            "libc": libc or "desconocida", "libc_version": version_libc or "desconocida",
            "float_repr_style": sys.float_repr_style}


def instantanea(objeto, *, nombre: str = "") -> dict:
    """La huella de un registro tal como lo ve ESTA máquina. No lee ni escribe ningún archivo sellado."""
    return {"nombre": nombre, "plataforma": plataforma(),
            "hojas": [{"ruta": h["ruta"], "clave": h["clave"], "clase": h["clase"],
                       # el valor va como repr exacto para que un flotante no pierda dígitos al serializarse
                       "valor": h["valor"], "bits": _bits(h["valor"])}
                      for h in T.hojas(objeto)]}


def desde_json(ruta, *, nombre: str = "") -> dict:
    """La instantánea de un registro ya almacenado. Lo abre en sólo lectura y no lo modifica."""
    ruta = Path(ruta)
    return instantanea(json.loads(ruta.read_text(encoding="utf-8")), nombre=nombre or ruta.name)


def _bits(valor):
    """El patrón de bits de un flotante, que es lo único con lo que se cuenta un ULP. `None` para lo que no lo es."""
    if isinstance(valor, bool) or not isinstance(valor, float):
        return None
    if math.isnan(valor) or math.isinf(valor):
        return None
    import struct
    return struct.unpack("<q", struct.pack("<d", valor))[0]


def ulp_entre(a, b) -> int | None:
    """Cuántos flotantes representables separan a los dos. `None` si alguno no es un flotante finito."""
    bits_a, bits_b = _bits(a), _bits(b)
    if bits_a is None or bits_b is None:
        return None
    # El patrón de bits de un negativo no es monótono: se lleva al espacio ordenado antes de restar.
    orden = lambda b: b if b >= 0 else -(b & 0x7FFFFFFFFFFFFFFF) - 1  # noqa: E731
    return abs(orden(bits_a) - orden(bits_b))


def _relativa(a, b):
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return None
    if isinstance(a, bool) or isinstance(b, bool):
        return None
    escala = max(abs(float(a)), abs(float(b)))
    return 0.0 if escala == 0 else abs(float(a) - float(b)) / escala


def comparar(a: dict, b: dict) -> dict:
    """Dos instantáneas, hoja por hoja. Ternario, y sin conceder ningún límite."""
    por_ruta_a = {h["ruta"]: h for h in a["hojas"]}
    por_ruta_b = {h["ruta"]: h for h in b["hojas"]}
    solo_a = sorted(set(por_ruta_a) - set(por_ruta_b))
    solo_b = sorted(set(por_ruta_b) - set(por_ruta_a))
    violaciones, magnitudes = [], []
    for ruta in sorted(set(por_ruta_a) & set(por_ruta_b)):
        hoja_a, hoja_b = por_ruta_a[ruta], por_ruta_b[ruta]
        if hoja_a["valor"] == hoja_b["valor"] and hoja_a["bits"] == hoja_b["bits"]:
            continue
        # La clase se toma de la instantánea de la izquierda y se comprueba contra la otra: una hoja que cambió de
        # clase entre plataformas es, por sí sola, una violación de exactitud.
        if hoja_a["clase"] != hoja_b["clase"]:
            violaciones.append({"ruta": ruta, "motivo": "la clase de la hoja no es la misma",
                                "clase_a": hoja_a["clase"], "clase_b": hoja_b["clase"]})
            continue
        if hoja_a["clase"] in T.EXIGEN_EXACTITUD:
            violaciones.append({"ruta": ruta, "clase": hoja_a["clase"], "motivo": "clase que exige exactitud",
                                "valor_a": hoja_a["valor"], "valor_b": hoja_b["valor"]})
            continue
        magnitudes.append({"ruta": ruta, "clave": hoja_a["clave"],
                           "valor_a": hoja_a["valor"], "valor_b": hoja_b["valor"],
                           "ulp": ulp_entre(hoja_a["valor"], hoja_b["valor"]),
                           "relativa": _relativa(hoja_a["valor"], hoja_b["valor"])})
    # Una hoja que existe en una plataforma y no en la otra NO es una magnitud que difiere: es estructura.
    for ruta in solo_a + solo_b:
        violaciones.append({"ruta": ruta, "motivo": "la hoja existe en una sola de las dos instantáneas"})
    if violaciones:
        veredicto = "VIOLACION_DE_EXACTITUD"
    elif magnitudes:
        veredicto = "SOLO_MAGNITUDES_DIFIEREN"
    else:
        veredicto = "IDENTICOS"
    return {"veredicto": veredicto,
            "plataformas": {"a": a["plataforma"], "b": b["plataforma"]},
            "misma_plataforma": a["plataforma"] == b["plataforma"],
            "hojas_comparadas": len(set(por_ruta_a) & set(por_ruta_b)),
            "violaciones": violaciones,
            "magnitudes_que_difieren": magnitudes,
            "por_tipo_de_magnitud": _por_tipo(magnitudes),
            "limites": {},
            "significa": NO_ES_APROBADO if veredicto == "SOLO_MAGNITUDES_DIFIEREN" else (
                "ninguna hoja difiere" if veredicto == "IDENTICOS" else
                "al menos una hoja de una clase que exige exactitud difiere, y eso no lo afloja ningún límite")}


def _por_tipo(magnitudes: list) -> dict:
    """Las magnitudes que difieren, agrupadas por el NOMBRE de su hoja: el reparto sobre el que un límite tendría
    que justificarse, y la razón de que no pueda haber uno global. No propone ninguno."""
    grupos: dict = {}
    for m in magnitudes:
        grupo = grupos.setdefault(m["clave"], {"cuantas": 0, "ulp_maximo": 0, "relativa_maxima": 0.0,
                                               "limite_propuesto": None})
        grupo["cuantas"] += 1
        if m["ulp"] is not None:
            grupo["ulp_maximo"] = max(grupo["ulp_maximo"], m["ulp"])
        if m["relativa"] is not None:
            grupo["relativa_maxima"] = max(grupo["relativa_maxima"], m["relativa"])
    return dict(sorted(grupos.items(), key=lambda par: -par[1]["cuantas"]))
